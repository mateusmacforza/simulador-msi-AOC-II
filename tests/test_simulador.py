import pytest
from src.simulador import Simulador
from src.cache import Cache
from src.main import executar_experimentos

@pytest.mark.parametrize('config', [(5,16,64),(4,20,64),(4,16,32)])
def test_configuracao_invalida(config):
    with pytest.raises(ValueError): Simulador(*config)

def test_configuracao_valida():
    s = Simulador(4,16,64)
    assert (s.num_nucleos,s.num_entradas,s.tamanho_linha)==(4,16,64)
    assert len(s.caches)==4 and not s.historico
    assert all(l.estado=='I' for c in s.caches for l in c.linhas)
    assert s.caches[0].linhas[0] is not s.caches[1].linhas[0]
    assert s.caches[0].linhas[0] is not s.caches[0].linhas[1]
    assert s.obter_resumo()['taxa_misses']==0

def test_mapeamento():
    c=Cache(16,64)
    assert c.decodificar_endereco(0x4c8)==(1,3,8)
    assert not c.verificar_hit(0)

def estados(s, endereco):
    return [c.obter_linha(endereco).estado if c.verificar_hit(endereco) else 'I' for c in s.caches]

def test_sequencia_msi():
    s=Simulador(4,16,64)
    for op, esperado in [((0,'R',64),'SIII'),((1,'R',64),'SSII'),((2,'W',64),'IIMI'),((0,'R',64),'SISI')]:
        s.executar(*op)
        assert estados(s,64)==list(esperado)
    r=s.obter_resumo()
    assert (r['misses'],r['write_backs'],r['invalidacoes'])==(4,1,2)

def test_upgrade_e_hits():
    s=Simulador(4,16,64)
    s.executar(0,'R',0); s.executar(1,'R',4)
    r=s.executar(0,'W',8)
    assert r['hit'] and r['operacao_barramento']=='BusUpgr' and r['invalidacoes']==1
    assert s.executar(0,'W',0)['operacao_barramento'] is None
    assert s.executar(0,'R',0)['hit']
    assert s.obter_resumo()['taxa_misses']==40

def test_substituicao_modificada():
    s=Simulador(4,16,64)
    s.executar(0,'W',0)
    r=s.executar(0,'R',1024)
    assert not r['hit'] and r['write_backs']==1 and r['invalidacoes']==0
    assert r['eventos_write_back'][0]['endereco']==0

def test_escrita_remota_modificada():
    s=Simulador(4,16,64)
    s.executar(0,'W',0)
    r=s.executar(1,'W',0)
    assert r['write_backs']==1 and r['invalidacoes']==1
    assert estados(s,0)==list('IMII')

def test_tag_diferente_nao_invalida():
    s=Simulador(4,16,64)
    s.executar(0,'W',0)
    r=s.executar(1,'W',1024)
    assert r['invalidacoes']==0 and r['write_backs']==0
    assert estados(s,0)==list('MIII')

def test_experimentos(tmp_path):
    for n in (4,8,16):
        (tmp_path/f'core{n}.txt').write_text('0 R 0x40\n1 W 0x40\n')
    saida=tmp_path/'saida'
    assert len(executar_experimentos(tmp_path,saida))==18
    assert len(list(saida.glob('*.csv')))==19
