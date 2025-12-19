import json

with open('deep_search_quality_report.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print('=' * 80)
print('ANALYSE DE LISIBILITÉ - Contenu Grand Public vs Trop Technique')
print('=' * 80)

for i, r in enumerate(data['results']):
    q = r["question"]
    domain = r["domain"]
    preview = r.get('synthesis_preview', '')
    
    print(f'\n[{i+1}] {domain}')
    print(f'Q: {q}')
    print('-' * 60)
    print(f'{preview}')
    print('\n')
