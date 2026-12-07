from .cache import Cache
from .protocolo import ProtocoloMSI

class Simulador:
    def __init__(self, num_nucleos, num_entradas, tamanho_linha):
        if num_nucleos not in (4, 8, 16):
            raise ValueError('O número de núcleos deve ser 4, 8 ou 16.')
        if num_entradas not in (16, 32, 64):
            raise ValueError('O número de entradas deve ser 16, 32 ou 64.')
        if tamanho_linha not in (64, 128):
            raise ValueError('O tamanho da linha deve ser 64 ou 128 bytes.')
        self.num_nucleos = num_nucleos
        self.num_entradas = num_entradas
        self.tamanho_linha = tamanho_linha
        self.caches = [Cache(num_entradas, tamanho_linha) for _ in range(num_nucleos)]
        self.protocolo = ProtocoloMSI(self.caches)
        self.historico = []

    def executar(self, id_nucleo, operacao, endereco):
        if not isinstance(id_nucleo, int) or not 0 <= id_nucleo < self.num_nucleos:
            raise ValueError('Núcleo inválido.')
        if not isinstance(endereco, int) or not 0 <= endereco < 2**32:
            raise ValueError('Endereço inválido.')
        if operacao not in ('R', 'W'):
            raise ValueError('Operação deve ser R ou W.')
        metodo = self.protocolo.ler if operacao == 'R' else self.protocolo.escrever
        registro = metodo(id_nucleo, endereco)
        self.historico.append(registro)
        return registro

    def obter_resumo(self):
        total = len(self.historico)
        hits = sum(r['hit'] for r in self.historico)
        misses = total - hits
        return dict(num_nucleos=self.num_nucleos, num_entradas=self.num_entradas,
                    tamanho_linha=self.tamanho_linha, total_operacoes=total,
                    hits=hits, misses=misses, taxa_misses=100 * misses / total if total else 0.0,
                    write_backs=sum(r['write_backs'] for r in self.historico),
                    invalidacoes=sum(r['invalidacoes'] for r in self.historico))
