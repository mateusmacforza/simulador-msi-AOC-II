class ProtocoloMSI:
    def __init__(self, caches):
        self.caches = caches

    def ler(self, id_nucleo, endereco):
        return self._acessar(id_nucleo, endereco, 'R')

    def escrever(self, id_nucleo, endereco):
        return self._acessar(id_nucleo, endereco, 'W')

    def _acessar(self, id_nucleo, endereco, operacao):
        cache = self.caches[id_nucleo]
        tag, indice, offset = cache.decodificar_endereco(endereco)
        linha = cache.obter_linha(endereco)
        hit = cache.verificar_hit(endereco)
        anterior = linha.estado if hit else 'I'
        registro = dict(nucleo=id_nucleo, operacao=operacao, endereco=endereco,
                        hit=hit, indice=indice, tag=tag, offset=offset,
                        transicao_processador='', operacao_barramento=None,
                        transicoes_barramento=[], write_backs=0, invalidacoes=0,
                        cache_para_cache=False, substituicao=None, eventos_write_back=[])
        if not hit and linha.estado != 'I':
            bloco_antigo = (linha.tag * cache.num_entradas + indice) * cache.tamanho_linha
            registro['substituicao'] = dict(endereco=bloco_antigo, transicao=f'{linha.estado} -> I')
            if linha.estado == 'M':
                self._registrar_write_back(registro, id_nucleo, bloco_antigo, 'substituicao')
        if operacao == 'R':
            novo = anterior if hit else 'S'
            barramento = None if hit else 'BusRd'
        else:
            novo = 'M'
            barramento = 'BusRdX' if not hit else ('BusUpgr' if anterior == 'S' else None)
        registro['operacao_barramento'] = barramento
        if barramento:
            self._barramento(id_nucleo, endereco, barramento, registro)
        linha.tag, linha.estado = tag, novo
        registro['transicao_processador'] = f'{anterior} -> {novo}'
        return registro

    def _registrar_write_back(self, registro, nucleo, endereco, motivo):
        registro['write_backs'] += 1
        tamanho = self.caches[nucleo].tamanho_linha
        registro['eventos_write_back'].append(dict(nucleo=nucleo, endereco=endereco // tamanho * tamanho, motivo=motivo))

    def _barramento(self, solicitante, endereco, operacao, registro):
        for nucleo, cache in enumerate(self.caches):
            if nucleo == solicitante or not cache.verificar_hit(endereco):
                continue
            linha = cache.obter_linha(endereco)
            anterior = linha.estado
            if operacao == 'BusUpgr' and anterior == 'M':
                raise RuntimeError('Estado MSI incoerente: BusUpgr diante de M.')
            novo = 'S' if operacao == 'BusRd' else 'I'
            if anterior == 'M':
                self._registrar_write_back(registro, nucleo, endereco, 'barramento')
            if novo == 'I':
                registro['invalidacoes'] += 1
            linha.estado = novo
            if anterior != novo:
                registro['transicoes_barramento'].append(dict(nucleo=nucleo, transicao=f'{anterior} -> {novo}'))
