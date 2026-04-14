import re

with open('main.html', 'r', encoding='utf-8') as f:
    content = f.read()

find_pattern = r'(                        <h4 class="text-\[10px\] font-black uppercase text-amber-500 mb-2 tracking-widest pl-2">Advanced Functional Authority</h4>\n).*?(        // === 7\. DIRECT STOCK ADD ===)'

replace_string = r'''\1                        <div class="grid grid-cols-2 gap-2">${funcChecks}</div>
                    </div>
                </div>`, `<button onclick="saveUsrPrep()" class="bg-green-600 text-white px-8 py-3 rounded-xl font-black shadow-lg">Create / Save User</button>`);
        };
        window.saveUsrPrep = () => {
            window.tempData.permissions = Array.from(document.querySelectorAll('.perm-chk:checked')).map(x => x.value);
            confirmAction("Confirm User?", "saveUsrExec");
        };
        window.saveUsrExec = async () => {
            if (window.tempData.id) await updateDoc(doc(db, "users", window.tempData.id), window.tempData); else await addDoc(collection(db, "users"), window.tempData);
            loadUsers(); closeModal();
        };
        window.delUsr = async (id) => { await deleteDoc(doc(db, "users", id)); loadUsers(); };

\2'''

# Using re.DOTALL so .*? matches newlines
new_content = re.sub(find_pattern, replace_string, content, count=1, flags=re.DOTALL)

with open('main.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(new_content)

print("Patch applied successfully.")
