"""读取本地工程资料并检查交付文件之间的关联。"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
FILES = ['catalogs/zh-1.notice', 'catalogs/en-1.notice', 'catalogs/zh-2.notice', 'catalogs/en-2.notice', 'contracts.json', 'inventory.json', 'calls.ndjson']


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def lines(name):
    return [json.loads(line) for line in (ROOT / name).read_text(encoding='utf-8').splitlines() if line.strip()]


def inspect():
    calls = lines('calls.ndjson')
    inside = [r for r in calls[1:6] if r['op'] == 'request']
    assert {r['site'] for r in inside} == {calls[0]['site']}
    assert next(i for i,r in enumerate(calls) if r['op'] == 'finish_play' and r['id'] == 'p2') > next(i for i,r in enumerate(calls) if r['op'] == 'receive_locale' and r['locale'] == 'zh')
    assert (ROOT / 'catalogs/en-2.notice').is_file() and (ROOT / 'catalogs/zh-2.notice').is_file()
    profile = next(r for r in read('inventory.json') if r['id'] == calls[0]['site'])
    assert calls[0]['message'] in read('contracts.json')['published'][profile['contract']]
    return f'{len(calls)} 条终端操作，含跨发布期的短屏请求'


if __name__ == '__main__':
    print(inspect())
