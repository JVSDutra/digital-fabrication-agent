"""Cliente local do MCP nativo do Orca; token fica apenas na memoria do processo.

Uso de inspecao: python examples/orca_mcp_client.py --profile <datadir> --tool app_state
Nao inicia, envia ou controla jobs de impressora. Nao registra token/discovery em logs.
"""
import argparse
import json
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request


class OrcaError(RuntimeError):
    pass


class OrcaClient:
    # Interface restrita ao escopo dos exemplos; nenhuma operacao de impressora/rede/conta.
    ALLOWED = {
        'app_state', 'app_wait', 'app_log', 'tool_list', 'tool_describe',
        'preferences_get', 'preset_list', 'preset_select', 'settings_get', 'settings_set',
        'dialog_answer', 'printer_list_models', 'printer_install',
        'project_new', 'project_save', 'project_open', 'project_import', 'project_export',
        'object_list', 'object_describe', 'object_transform', 'object_arrange',
        'plate_list', 'plate_slice', 'plate_slice_stats', 'plate_export_gcode',
        'view_set', 'window_screenshot', 'window_list', 'window_set',
        'replay_export', 'design_new', 'design_describe', 'design_import_step',
        'design_export_step', 'design_commit_to_plate', 'design_measure', 'design_interference',
        'sketch_create', 'sketch_draw', 'sketch_finish', 'sketch_describe',
        'solid_extrude', 'solid_hole', 'solid_boolean', 'solid_fillet', 'solid_chamfer',
        'body_transform', 'body_describe', 'body_mass_properties', 'body_set',
        'feature_edit', 'feature_describe', 'construct_plane', 'variable_set',
    }

    def __init__(self, profile, journal=None):
        discovery = json.loads((Path(profile) / 'mcp' / 'server.json').read_text(encoding='utf-8-sig'))
        self.url = discovery['url']
        parsed = urllib.parse.urlparse(self.url)
        if parsed.scheme != 'http' or parsed.hostname != '127.0.0.1' or parsed.path != '/mcp':
            raise OrcaError('A descoberta deve apontar ao MCP HTTP local em 127.0.0.1.')
        self._token = discovery['token']
        self._id = 0
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.journal = Path(journal) if journal else None
        if self.journal:
            self.journal.parent.mkdir(parents=True, exist_ok=True)
        self.server = self.rpc('initialize', {
            'protocolVersion': '2025-11-25', 'capabilities': {},
            'clientInfo': {'name': 'digital-fabrication-examples', 'version': '0.1'},
        })

    def rpc(self, method, params):
        self._id += 1
        payload = {'jsonrpc': '2.0', 'id': self._id, 'method': method, 'params': params}
        request = urllib.request.Request(self.url, data=json.dumps(payload).encode(), headers={
            'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream',
            'Authorization': 'Bearer ' + self._token,
        })
        try:
            with self._opener.open(request, timeout=55) as response:
                data = json.load(response)
        except urllib.error.HTTPError as exc:
            # Nao incluir corpo de erro: pode refletir informacao da descoberta/autorizacao.
            raise OrcaError(f'MCP HTTP {exc.code}; nenhuma mutacao foi repetida.') from None
        if 'error' in data:
            raise OrcaError(json.dumps(data['error'], ensure_ascii=False))
        return data.get('result', {})

    def call(self, tool, arguments=None):
        if tool not in self.ALLOWED:
            raise OrcaError('Comando fora do escopo local dos exemplos: ' + tool)
        arguments = arguments or {}
        result = self.rpc('tools/call', {'name': 'tool_call', 'arguments': {'tool': tool, 'args': arguments}})
        texts = [x['text'] for x in result.get('content', []) if x.get('type') == 'text']
        value = None
        if texts:
            try:
                value = json.loads(texts[0])
            except json.JSONDecodeError:
                value = {'text': '\n'.join(texts)}
        if value is None:
            value = result.get('structuredContent', {})
        if self.journal:
            # Logs de trabalho locais; capturas/base64 e token nao entram no registro.
            record = {'tool': tool, 'arguments': arguments, 'result': value, 'isError': bool(result.get('isError'))}
            safe = json.dumps(record, ensure_ascii=False).replace(self._token, '<redacted>')
            with self.journal.open('a', encoding='utf-8') as stream:
                stream.write(safe + '\n')
        if result.get('isError'):
            raise OrcaError(json.dumps(value, ensure_ascii=False))
        return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', required=True)
    parser.add_argument('--tool', default='app_state')
    parser.add_argument('--arguments', default='{}', help='JSON de argumentos da ferramenta')
    parser.add_argument('--journal')
    args = parser.parse_args()
    client = OrcaClient(args.profile, args.journal)
    print(json.dumps(client.call(args.tool, json.loads(args.arguments)), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
