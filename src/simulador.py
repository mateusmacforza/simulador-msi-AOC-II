
class Simulador:

    def __init__(self, num_nucleos, num_entradas, tamanho_linha):

        if num_nucleos not in (4, 8, 16):
            raise ValueError("O número de núcleos deve ser 4, 8 ou 16.")

        if num_entradas not in (16, 32, 64):
            raise ValueError("O número de entradas deve ser 16, 32 ou 64.")

        if tamanho_linha not in (64, 128):
            raise ValueError("O tamanho da linha deve ser 64 ou 128 bytes.")

        self.num_nucleos = num_nucleos
        self.num_entradas = num_entradas
        self.tamanho_linha = tamanho_linha

        self.caches = []
        self.historico = []
