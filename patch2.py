import re

with open('main.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace corrupted supModal with corrected functions
find1 = r'''        window.supModal = async \(id = null\) => {
            let d = { name: '', contact: '' }; if \(id\) d = \(await getDoc\(doc\(db, "suppliers", id\)\)\).data\(\);
            const snap = await getDocs\(collection\(db, "users"\)\);
            document.getElementById\('app'\).innerHTML = `
                <div class="flex justify-between mb-4"><h3 class="font-bold text-xl">User Access</h3><button onclick="usrWiz1\(\)" class="btn bg-blue-600 text-white px-4 py-2 rounded font-bold">\+ New User</button></div>
                <div class="card overflow-hidden">
                    <table class="w-full text-left">
                        <thead class="bg-slate-100 uppercase text-xs font-bold text-slate-500"><tr><th class="p-3">Username</th><th class="p-3">Full Name</th><th class="p-3">Locations</th><th class="p-3">Actions</th></tr></thead>
                        <tbody>\$\{snap.docs.map\(d => `<tr class="border-b hover:bg-slate-50"><td class="p-3 font-bold text-blue-600">\$\{d.data\(\).username\}</td><td class="p-3 font-bold">\$\{d.data\(\).fullName\}</td><td class="p-3 text-xs w-48">\$\{d.data\(\).allowedLocs\?.join\(', '\)\}</td><td class="p-3"><button onclick="usrWiz1\('\$\{d.id\}'\)" class="text-blue-500 font-bold mr-2">Edit</button><button onclick="confirmAction\('Delete\?', 'delUsr', '\$\{d.id\}'\)" class="text-red-500 font-bold">Del</button></td></tr>`\).join\(''\)\}</tbody>
                    </table>
                </div>`;
        }'''

replace1 = r'''        window.supModal = async (id = null) => {
            let d = { name: '', contact: '' }; if (id) d = (await getDoc(doc(db, "suppliers", id))).data();
            window.openModal("Supplier", 
                `<label class="font-bold text-xs uppercase text-slate-400 mb-1 block">Name</label><input id="s-n" class="p-2 border border-slate-300 rounded w-full mb-3 focus:outline-none focus:border-blue-500" value="${d.name}">
                 <label class="font-bold text-xs uppercase text-slate-400 mb-1 block">Contact</label><input id="s-c" class="p-2 border border-slate-300 rounded w-full focus:outline-none focus:border-blue-500" value="${d.contact}">`,
                `<button onclick="window.saveSup('${id || ''}')" class="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded font-bold">Save</button>`
            );
        };
        window.saveSup = async (id) => {
            const data = { name: document.getElementById('s-n').value, contact: document.getElementById('s-c').value };
            if (id) await updateDoc(doc(db, "suppliers", id), data); else await addDoc(collection(db, "suppliers"), data);
            closeModal(); loadSuppliers();
        };
        window.delSup = async (id) => { await deleteDoc(doc(db, "suppliers", id)); loadSuppliers(); };

        // === 5. LOCATIONS ===
        async function loadLocations() {
            const snap = await getDocs(collection(db, "locations"));
            document.getElementById('app').innerHTML = `
                <div class="flex justify-between mb-4"><h3 class="font-bold text-xl">Locations</h3><button onclick="locModal()" class="btn bg-blue-600 text-white px-4 py-2 rounded font-bold">+ New Location</button></div>
                <div class="card overflow-hidden">
                    <table class="w-full text-left">
                        <thead class="bg-slate-100 uppercase text-xs font-bold text-slate-500"><tr><th class="p-3">Name</th><th class="p-3">Actions</th></tr></thead>
                        <tbody>${snap.docs.map(d => `<tr class="border-b hover:bg-slate-50"><td class="p-3 font-bold">${d.data().name}</td><td class="p-3"><button onclick="locModal('${d.id}')" class="text-blue-500 font-bold mr-2">Edit</button><button onclick="confirmAction('Delete?', 'delLoc', '${d.id}')" class="text-red-500 font-bold">Del</button></td></tr>`).join('')}</tbody>
                    </table>
                </div>`;
        }
        window.locModal = async (id = null) => {
            let d = { name: '' }; if (id) d = (await getDoc(doc(db, "locations", id))).data();
            window.openModal("Location", 
                `<label class="font-bold text-xs uppercase text-slate-400 mb-1 block">Name</label><input id="l-n" class="p-2 border border-slate-300 rounded w-full focus:outline-none focus:border-blue-500" value="${d.name}">`,
                `<button onclick="window.saveLoc('${id || ''}')" class="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded font-bold">Save</button>`
            );
        };
        window.saveLoc = async (id) => {
            const data = { name: document.getElementById('l-n').value };
            if (id) await updateDoc(doc(db, "locations", id), data); else await addDoc(collection(db, "locations"), data);
            closeModal(); loadLocations();
        };
        window.delLoc = async (id) => { await deleteDoc(doc(db, "locations", id)); loadLocations(); };

        // === 6. USERS LOGIC ===
        async function loadUsers() {
            const snap = await getDocs(collection(db, "users"));
            document.getElementById('app').innerHTML = `
                <div class="flex justify-between mb-4"><h3 class="font-bold text-xl">User Access</h3><button onclick="usrWiz1()" class="btn bg-blue-600 text-white px-4 py-2 rounded font-bold">+ New User</button></div>
                <div class="card overflow-hidden">
                    <table class="w-full text-left">
                        <thead class="bg-slate-100 uppercase text-xs font-bold text-slate-500"><tr><th class="p-3">Username</th><th class="p-3">Full Name</th><th class="p-3">Locations</th><th class="p-3">Actions</th></tr></thead>
                        <tbody>${snap.docs.map(d => `<tr class="border-b hover:bg-slate-50"><td class="p-3 font-bold text-blue-600">${d.data().username}</td><td class="p-3 font-bold">${d.data().fullName}</td><td class="p-3 text-xs w-48">${d.data().allowedLocs?.join(', ')}</td><td class="p-3"><button onclick="usrWiz1('${d.id}')" class="text-blue-500 font-bold mr-2">Edit</button><button onclick="confirmAction('Delete?', 'delUsr', '${d.id}')" class="text-red-500 font-bold">Del</button></td></tr>`).join('')}</tbody>
                    </table>
                </div>`;
        }'''

content = re.sub(find1, replace1, content, count=1)


# Replace loadDirectStock with EXACT user mock image styling
find2 = r'        async function loadDirectStock\(\) \{.*?\n        \};'

replace2 = r'''        async function loadDirectStock() {
            const snap = await getDocs(collection(db, "items"));
            const items = snap.docs.map(d => d.data());
            
            document.getElementById('app').innerHTML = `
                <div class="flex flex-col items-center justify-center p-4">
                    <div class="w-full max-w-lg bg-white rounded-2xl shadow-[0_2px_15px_-3px_rgba(0,0,0,0.07),0_10px_20px_-2px_rgba(0,0,0,0.04)] overflow-hidden border border-slate-100 p-8 pt-10">
                        <h2 class="text-[22px] font-bold text-slate-700 tracking-tight mb-8">Direct Stock Entry</h2>
                        
                        <div class="space-y-6">
                            <div>
                                <label class="block text-[11px] font-black uppercase text-slate-400 tracking-wider mb-2">Item Name</label>
                                <select id="da-i" class="w-full p-3.5 bg-white border border-slate-200 rounded-lg text-sm text-slate-700 font-medium focus:outline-none focus:border-blue-500 hover:border-slate-300 transition-colors appearance-none cursor-pointer">
                                    <option value="" disabled selected>Select Item</option>
                                    ${items.map(d => `<option value="${d.code}">${d.name}</option>`).join('')}
                                </select>
                            </div>
                            
                            <div>
                                <label class="block text-[11px] font-black uppercase text-slate-400 tracking-wider mb-2">Quantity</label>
                                <input id="da-q" type="number" placeholder="Enter Qty" class="w-full p-3.5 bg-white border border-slate-200 rounded-lg text-sm text-slate-700 font-medium focus:outline-none focus:border-blue-500 hover:border-slate-300 transition-colors placeholder:text-slate-400">
                            </div>
                            
                            <div>
                                <label class="block text-[11px] font-black uppercase text-slate-400 tracking-wider mb-2">Expiry Date</label>
                                <input id="da-e" type="date" placeholder="dd/mm/yyyy" class="w-full p-3.5 bg-white border border-slate-200 rounded-lg text-sm text-slate-500 font-medium focus:outline-none focus:border-blue-500 hover:border-slate-300 transition-colors cursor-pointer block style-date-picker">
                            </div>
                        </div>
                        
                        <div class="mt-8">
                            <button onclick="window.saveDAExec()" class="w-full bg-[#2563eb] hover:bg-blue-700 text-white py-3.5 rounded-lg font-bold text-[15px] transition-colors active:transform active:scale-[0.99] shadow-md shadow-blue-500/20">
                                Add Stock
                            </button>
                        </div>
                    </div>
                </div>
            `;
        }
        
        window.saveDAExec = async () => {
            const i = document.getElementById('da-i').value;
            const q = parseFloat(document.getElementById('da-q').value) || 0;
            const e = document.getElementById('da-e').value;
            if (!i || q <= 0 || !e) return alert("Select Item, Valid Qty & Expiry");

            try {
                const c = "DIR-" + Date.now().toString().slice(-6);
                await addDoc(collection(db, "stocks"), {
                    itemCode: i, qty: q, exp: e, loc: session.loc,
                    ref: c, type: 'DIRECT_STOCK', date: new Date().toISOString()
                });
                
                await logHistory(c, "DIRECT_STOCK_ADD", q);
                window.showCreatedDoc(c, 'DIRECT STOCK ENTRY');
                loadPage('direct_stock');
            } catch (err) {
                alert("Error saving: " + err.message);
            }
        };'''

content = re.sub(find2, replace2, content, count=1, flags=re.DOTALL)

with open('main.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(content)

print("Patch applied")
