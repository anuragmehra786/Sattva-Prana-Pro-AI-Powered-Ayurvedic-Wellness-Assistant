

import json


with open('knowledge_base.json', 'r') as f:
    knowledge_base = json.load(f)

with open('knowledge_scheme.json', 'r') as f:
    knowledge_scheme = json.load(f)

converted_knowledge = []

for item in knowledge_base:
    converted_item = {key: item.get(key, '') for key in knowledge_scheme}
    converted_knowledge.append(converted_item)

with open('converted_knowledge.json', 'w') as f:
    json.dump(converted_knowledge, f)