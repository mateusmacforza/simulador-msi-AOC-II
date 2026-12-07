from dataclasses import dataclass

@dataclass
class LinhaCache:
    tag: int | None = None
    estado: str = 'I'

class Cache:
    def __init__(self, num_entradas, tamanho_linha):
        self.num_entradas = num_entradas
        self.tamanho_linha = tamanho_linha
        self.linhas = [LinhaCache() for _ in range(num_entradas)]

    def decodificar_endereco(self, endereco):
        bloco, offset = divmod(endereco, self.tamanho_linha)
        tag, indice = divmod(bloco, self.num_entradas)
        return tag, indice, offset

    def obter_linha(self, endereco):
        return self.linhas[self.decodificar_endereco(endereco)[1]]

    def verificar_hit(self, endereco):
        tag, _, _ = self.decodificar_endereco(endereco)
        linha = self.obter_linha(endereco)
        return linha.estado != 'I' and linha.tag == tag
