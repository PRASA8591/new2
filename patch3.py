import re

with open('main.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix Direct GRN Finalization saving against item.code
find1 = r'''                    const itemRef = doc\(db, "items", item\.code\);
                    batch\.update\(itemRef, \{ cost: item\.cost, sellingPrice: item\.selling \}\);'''

replace1 = r'''                    const qI = query(collection(db, "items"), where("code", "==", item.code));
                    const sI = await getDocs(qI);
                    if (!sI.empty) batch.update(sI.docs[0].ref, { cost: item.cost, sell: item.selling });'''

text = re.sub(find1, replace1, text, count=1)

# Remove Direct Entry filter option in GRN
find2 = r'''\s*<button onclick="window\.filterGRNList\('DIRECT'\)"[^>]+>Direct Entry</button>'''
text = re.sub(find2, '', text, count=1)

with open('main.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(text)

print("Patch 3 applied")
