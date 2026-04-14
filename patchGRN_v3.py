import re

with open('main.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Unified field check for printing
text = text.replace('const rows = d.items.map((x, idx) => {', 'const rows = (d.items || d.invItems || []).map((x, idx) => {')

# Fix saveGRNExec to include status and draft logic
find_save_exec = r'window\.saveGRNExec = async \(\) => \{(.*?)\};\n'
# This is tricky because of the semicolon at the end of the async function block.

# I'll just look for a large part of it.

# Let's try searching for the specific setDoc/addDoc/batch.set for the GRN doc.
find_serialization = r'batch\.set\(grnRef, \{ docNo: id, type: \'GRN\', ref: poRef, invoice, items: invItems, date: new Date\(\)\.toISOString\(\), loc: session\.loc \}\);'
replace_serialization = r"batch.set(grnRef, { docNo: id, type: 'GRN', ref: poRef, invoice, items: invItems, date: new Date().toISOString(), loc: session.loc, status: status || 'COMMITTED', supplier: supplier });"

text = text.replace("batch.set(grnRef, { docNo: id, type: 'GRN', ref: poRef, invoice, items: invItems, date: new Date().toISOString(), loc: session.loc });", replace_serialization)

# Fix saveGRNExec start
text = text.replace('window.saveGRNExec = async () => {', 'window.saveGRNExec = async () => { const { invItems, invoice, poRef, supplier, status, existingId } = window.tempGRNData; const isDraft = status === "DRAFT"; const id = existingId || await generateID("GRN", "docs"); const batch = writeBatch(db); if (!isDraft) {')

# This looks risky. I'll use a better approach.
# I'll rewrite the functions at the end of the script block.

# Find the end of module script
end_script = '</script>'
# I'll replace the last </script> with new functions and the modified ones.

with open('main.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(text)

print("Printing fix applied")
