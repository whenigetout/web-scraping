import json

with open('jav_codes.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

with_code = [item for item in data if item["jav_code"]]

with open('with_codes', 'w', encoding='utf-8') as f:
    json.dump(with_code, f, indent=2, ensure_ascii=False)

no_code = [item for item in data if not item["jav_code"]]
no_code_filenames = [(item["dir"].split("\\"))[0] + "\\" + item["filename"] for item in no_code]
no_code_drives = [(item["dir"].split("\\"))[0] for item in no_code]

print(len(no_code))
print("\n".join(no_code_filenames))