import re

with open('main.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update loadGRN to show Drafts and consolidate logic
find_loadgrn = r'''        async function loadGRN\(\) \{
            const raw = await getDocs\(query\(collection\(db, "docs"\), where\("type", "==", "GRN"\), where\("loc", "==", session\.loc\)\)\);
            const filtered = raw\.docs\.sort\(\(a, b\) => new Date\(b\.data\(\)\.date\) - new Date\(a\.data\(\)\.date\)\);
            const snap = \{ docs: filtered \};

            // Stats
            let monthlyIn = 0;
            const now = new Date\(\);
            filtered\.forEach\(d => \{
                const data = d\.data\(\);
                const dDate = new Date\(data\.date\);
                if\(dDate\.getMonth\(\) === now\.getMonth\(\) && dDate\.getFullYear\(\) === now\.getFullYear\(\)\) \{
                    monthlyIn\+\+;
                \}
            \}\);

            document\.getElementById\('app'\)\.innerHTML = `
                <div class="animate-fade space-y-8">
                    <!-- Progress Summary -->
                    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
                        <div class="col-span-1 md:col-span-2 card p-8 bg-emerald-600 text-white shadow-2xl shadow-emerald-100 relative overflow-hidden">
                            <div class="relative z-10">
                                <h3 class="text-4xl font-black tracking-tighter mb-2 italic">Reception Logistics</h3>
                                <p class="text-\[11px\] font-black uppercase opacity-60 tracking-\[0.3em\]">Operational Stock Induction Center</p>
                            </div>
                            <div class="absolute -right-8 -bottom-8 opacity-10 rotate-12 scale-150">📥</div>
                        </div>
                        <div class="card p-6 bg-white border-2 border-slate-100 flex flex-col justify-center">
                            <div class="text-\[10px\] font-black text-slate-400 uppercase tracking-widest mb-1">Period Inbound</div>
                            <div class="text-3xl font-black text-emerald-600">\$\{monthlyIn\}</div>
                            <div class="text-\[9px\] font-bold text-slate-300">Total documents this month</div>
                        </div>
                        <div class="card p-6 bg-slate-900 border-2 border-slate-900 flex flex-col justify-center text-white">
                            <button onclick="createGRN\(\)" class="w-full group flex flex-col items-center gap-2">
                                <div class="w-12 h-12 bg-white/10 rounded-full flex items-center justify-center text-2xl group-hover:bg-emerald-500 group-hover:scale-110 transition-all">\+</div>
                                <span class="text-\[10px\] font-black uppercase tracking-\[0\.2em\]">New Stock Induction</span>
                            </button>
                        </div>
                    </div>

                    <!-- Strategic Connection: Approved Orders Pending Induction -->
                    <div id="grn-pending-po" class="space-y-4">
                         <div class="flex items-center justify-between px-2">
                             <h4 class="font-black text-\[10px\] uppercase text-emerald-600 tracking-\[0\.3em\] italic flex items-center gap-2">
                                 <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2\.5" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                                 Authorized Orders Awaiting Reception
                             </h4>
                         </div>
                         <div id="grn-waiting-ledger" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                             <div class="col-span-full py-12 text-center bg-white border-2 border-dashed border-slate-100 rounded-\[2rem\] text-slate-300 italic text-\[10px\] uppercase font-black tracking-widest animate-pulse">Syncing Procurement Authority\.\.\.</div>
                         </div>
                    </div>

                    <div class="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
                        <div class="flex items-center gap-4">
                             <div class="flex gap-1 p-1 bg-slate-200/50 rounded-xl">
                                <button onclick="window\.filterGRNList\('ALL'\)" class="grn-f-btn bg-emerald-600 text-white px-5 py-2 rounded-lg text-\[10px\] font-black uppercase tracking-widest transition-all shadow-md">History Ledger</button>
                                <button onclick="window\.filterGRNList\('PO'\)" class="grn-f-btn px-5 py-2 rounded-lg text-\[10px\] font-black uppercase tracking-widest transition-all text-slate-500 hover:text-emerald-600">PO Linked</button>
                                
                            </div>
                        </div>
                        <div class="flex flex-wrap items-center gap-3 w-full md:w-auto">
                            <div class="flex-1 md:flex-none bg-white p-2 border-2 border-slate-100 rounded-2xl flex items-center group focus-within:border-emerald-500 transition-all">
                                <input id="grn-find" placeholder="Search Document / INV\.\.\." class="border-none bg-transparent px-4 py-2 text-sm w-full md:w-48 focus:ring-0 font-bold text-slate-700">
                                <button onclick="viewOldGRNByNo\(\)" class="bg-slate-900 text-white px-5 py-2\.5 rounded-xl font-black text-\[10px\] uppercase tracking-widest hover:bg-emerald-600 transition shadow-lg">Scan Archive</button>
                            </div>
                        </div>
                    </div>

                    <div class="card overflow-hidden border border-slate-200 shadow-sm bg-white rounded-\[2rem\]">
                        <table class="w-full text-left" id="grn-table">
                            <thead class="bg-slate-50 border-b border-slate-100 uppercase text-\[10px\] font-black text-slate-400 tracking-widest">
                                <tr>
                                    <th class="p-6">GRN Reference</th>
                                    <th class="p-6">Traceability \(Ref\)</th>
                                    <th class="p-6">Invoice Context</th>
                                    <th class="p-6">System Date</th>
                                    <th class="p-6 text-right">Strategic Actions</th>
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-slate-50">
                                \$\{snap\.docs\.map\(d => \{
                                    const data = d\.data\(\);
                                    const isPO = !!data\.poRef && data\.poRef !== 'DIRECT';
                                    return `
                                    <tr class="hover:bg-slate-50/50 transition-colors group grn-row" data-type="\$\{isPO \? 'PO' : 'DIRECT'\}">
                                        <td class="p-6">
                                            <div class="font-black text-emerald-600 text-base font-mono">\$\{data\.docNo\}</div>
                                            <div class="text-\[9px\] font-black text-slate-300 uppercase italic">\$\{isPO \? 'Procurement Induction' : 'Manual Hand-In'\}</div>
                                        </td>
                                        <td class="p-6">
                                            <div class="text-xs font-black text-slate-700 font-mono">\$\{data\.poRef || data\.ref || '---'\}</div>
                                        </td>
                                        <td class="p-6">
                                            <div class="text-xs font-black text-slate-800 uppercase">\$\{data\.invoice\}</div>
                                            <div class="text-\[9px\] font-black text-slate-400 uppercase truncate max-w-\[150px\]">\$\{data\.supplier\}</div>
                                        </td>
                                        <td class="p-6 text-xs font-bold text-slate-500 font-mono">
                                            \$\{new Date\(data\.date\)\.toLocaleDateString\(\)\}
                                        </td>
                                        <td class="p-6 text-right">
                                            <button onclick="viewOldGRN\('\$\{d\.id\}'\)" class="hover:bg-slate-900 hover:text-white p-3 rounded-xl transition-all">
                                                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path></svg>
                                            </button>
                                        </td>
                                    </tr>\`;
                                \})\.join\(''\)\}
                            </tbody>
                        </table>
                    </div>
                </div>`;
'''

replace_loadgrn = r'''        async function loadGRN() {
            const raw = await getDocs(query(collection(db, "docs"), where("type", "==", "GRN"), where("loc", "==", session.loc)));
            const allDocs = raw.docs.sort((a, b) => new Date(b.data().date) - new Date(a.data().date));
            
            const historyDocs = allDocs.filter(d => d.data().status !== 'DRAFT');
            const draftDocs = allDocs.filter(d => d.data().status === 'DRAFT');

            // Stats
            let monthlyIn = historyDocs.length; 

            document.getElementById('app').innerHTML = `
                <div class="animate-fade space-y-8">
                    <!-- Progress Summary -->
                    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
                        <div class="col-span-1 md:col-span-2 card p-8 bg-emerald-600 text-white shadow-2xl shadow-emerald-100 relative overflow-hidden">
                            <div class="relative z-10">
                                <h3 class="text-4xl font-black tracking-tighter mb-2 italic">Reception Logistics</h3>
                                <p class="text-[11px] font-black uppercase opacity-60 tracking-[0.3em]">Operational Stock Induction Center</p>
                            </div>
                            <div class="absolute -right-8 -bottom-8 opacity-10 rotate-12 scale-150">📥</div>
                        </div>
                        <div class="card p-6 bg-white border-2 border-slate-100 flex flex-col justify-center">
                            <div class="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-1">Total Records</div>
                            <div class="text-3xl font-black text-emerald-600">${historyDocs.length}</div>
                            <div class="text-[9px] font-bold text-slate-300">Total documents at this location</div>
                        </div>
                        <div class="card p-6 bg-slate-900 border-2 border-slate-900 flex flex-col justify-center text-white">
                            <button onclick="createGRN()" class="w-full group flex flex-col items-center gap-2">
                                <div class="w-12 h-12 bg-white/10 rounded-full flex items-center justify-center text-2xl group-hover:bg-emerald-500 group-hover:scale-110 transition-all">+</div>
                                <span class="text-[10px] font-black uppercase tracking-[0.2em]">New Stock Induction</span>
                            </button>
                        </div>
                    </div>

                    <!-- Draft Section -->
                    ${draftDocs.length > 0 ? `
                        <div class="space-y-4">
                            <h4 class="font-black text-[10px] uppercase text-amber-600 tracking-[0.3em] italic flex items-center gap-2">
                                <span class="w-2 h-2 rounded-full bg-amber-500 animate-pulse"></span>
                                Draft Manifests Awaiting Finalization
                            </h4>
                            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                                ${draftDocs.map(d => {
                                    const data = d.data();
                                    return `
                                    <div onclick="viewOldGRN('${d.id}')" class="card p-5 bg-white border-2 border-amber-100 hover:border-amber-400 cursor-pointer transition-all shadow-sm">
                                        <div class="flex justify-between items-center mb-2">
                                            <div class="font-black text-xs text-amber-600 font-mono">${data.docNo}</div>
                                            <div class="text-[8px] font-black bg-amber-50 px-2 py-1 rounded text-amber-500 uppercase">DRAFT</div>
                                        </div>
                                        <div class="text-[10px] font-black text-slate-700 uppercase mb-1">${data.supplier}</div>
                                        <div class="flex justify-between items-center text-[9px] text-slate-400 font-bold">
                                            <span>INV: ${data.invoice}</span>
                                            <span>${new Date(data.date).toLocaleDateString()}</span>
                                        </div>
                                    </div>`;
                                }).join('')}
                            </div>
                        </div>
                    ` : ''}

                    <!-- Strategic Connection: Approved Orders Pending Induction -->
                    <div id="grn-pending-po" class="space-y-4">
                         <div class="flex items-center justify-between px-2">
                             <h4 class="font-black text-[10px] uppercase text-emerald-600 tracking-[0.3em] italic flex items-center gap-2">
                                 <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                                 Authorized Orders Awaiting Reception
                             </h4>
                         </div>
                         <div id="grn-waiting-ledger" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                             <div class="col-span-full py-12 text-center bg-white border-2 border-dashed border-slate-100 rounded-[2rem] text-slate-300 italic text-[10px] uppercase font-black tracking-widest animate-pulse">Syncing Procurement Authority...</div>
                         </div>
                    </div>

                    <div class="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
                        <div class="flex items-center gap-4">
                             <div class="flex gap-1 p-1 bg-slate-200/50 rounded-xl">
                                <button onclick="window.filterGRNList('ALL')" class="grn-f-btn bg-emerald-600 text-white px-5 py-2 rounded-lg text-[10px] font-black uppercase tracking-widest transition-all shadow-md">History Ledger</button>
                                <button onclick="window.filterGRNList('PO')" class="grn-f-btn px-5 py-2 rounded-lg text-[10px] font-black uppercase tracking-widest transition-all text-slate-500 hover:text-emerald-600">PO Linked</button>
                            </div>
                        </div>
                        <div class="flex flex-wrap items-center gap-3 w-full md:w-auto">
                            <div class="flex-1 md:flex-none bg-white p-2 border-2 border-slate-100 rounded-2xl flex items-center group focus-within:border-emerald-500 transition-all">
                                <input id="grn-find" placeholder="Search Document / INV..." class="border-none bg-transparent px-4 py-2 text-sm w-full md:w-48 focus:ring-0 font-bold text-slate-700">
                                <button onclick="viewOldGRNByNo()" class="bg-slate-900 text-white px-5 py-2.5 rounded-xl font-black text-[10px] uppercase tracking-widest hover:bg-emerald-600 transition shadow-lg">Scan Archive</button>
                            </div>
                        </div>
                    </div>

                    <div class="card overflow-hidden border border-slate-200 shadow-sm bg-white rounded-[2rem]">
                        <table class="w-full text-left" id="grn-table">
                            <thead class="bg-slate-50 border-b border-slate-100 uppercase text-[10px] font-black text-slate-400 tracking-widest">
                                <tr>
                                    <th class="p-6">GRN Reference</th>
                                    <th class="p-6">Traceability (Ref)</th>
                                    <th class="p-6">Invoice Context</th>
                                    <th class="p-6">System Date</th>
                                    <th class="p-6 text-right">Strategic Actions</th>
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-slate-50">
                                ${historyDocs.map(d => {
                                    const data = d.data();
                                    const isPO = !!data.poRef && data.poRef !== 'DIRECT';
                                    return `
                                    <tr class="hover:bg-slate-50/50 transition-colors group grn-row" data-type="${isPO ? 'PO' : 'DIRECT'}">
                                        <td class="p-6">
                                            <div class="font-black text-emerald-600 text-base font-mono">${data.docNo}</div>
                                            <div class="text-[9px] font-black text-slate-300 uppercase italic">${isPO ? 'Procurement Induction' : 'Manual Hand-In'}</div>
                                        </td>
                                        <td class="p-6">
                                            <div class="text-xs font-black text-slate-700 font-mono">${data.poRef || data.ref || '---'}</div>
                                        </td>
                                        <td class="p-6">
                                            <div class="text-xs font-black text-slate-800 uppercase">${data.invoice}</div>
                                            <div class="text-[9px] font-black text-slate-400 uppercase truncate max-w-[150px]">${data.supplier}</div>
                                        </td>
                                        <td class="p-6 text-xs font-bold text-slate-500 font-mono">
                                            ${new Date(data.date).toLocaleDateString()}
                                        </td>
                                        <td class="p-6 text-right">
                                            <button onclick="viewOldGRN('${d.id}')" class="hover:bg-slate-900 hover:text-white p-3 rounded-xl transition-all">
                                                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path></svg>
                                            </button>
                                        </td>
                                    </tr>`;
                                }).join('')}
                            </tbody>
                        </table>
                    </div>
                </div>`;
            window.loadGRNWaitingLedger();
        }'''

text = re.sub(find_loadgrn, replace_loadgrn, text, count=1, flags=re.DOTALL)

# 2. Update viewOldGRN to support Draft editing
find_viewoldgrn = r'''        window\.viewOldGRN = async \(id\) => \{
            const dSnap = await getDoc\(doc\(db, "docs", id\)\);
            const d = dSnap\.data\(\);
            
            const rows = d\.items\.map\(x => `'''

replace_viewoldgrn = r'''        window.viewOldGRN = async (id) => {
            const dSnap = await getDoc(doc(db, "docs", id));
            const d = dSnap.data();
            
            if (d.status === 'DRAFT') {
                closeModal();
                if (d.poRef === 'DIRECT') {
                    // Logic for reopening direct GRN draft if needed, but usually PO drafts are the priority
                    // Reusing PO link logic for simplicity if ref exists
                    await window.loadDraftInduction(d, id);
                } else {
                    await window.loadDraftInduction(d, id);
                }
                return;
            }

            const rows = (d.items || d.invItems || []).map(x => `'''

text = re.sub(find_viewoldgrn, replace_viewoldgrn, text, count=1)

# 3. Add loadDraftInduction function
find_script_end = r'\s+</script>'
add_logic = r'''
        window.loadDraftInduction = async (d, dbId) => {
            window.startPOInduction(); // To open the base modal structure
            
            // Wait a tick for modal to render
            setTimeout(async () => {
                document.getElementById('grn-po').value = d.poRef || '';
                window.tempPOId = d.poRef === 'DIRECT' ? null : d.poRef; // Need real doc ID here if PO
                window.activeDraftId = dbId;

                const itemsSnap = await getDocs(collection(db, "items"));
                const allItems = itemsSnap.docs.map(i => i.data());

                document.getElementById('grn-area').classList.remove('hidden');
                document.getElementById('g-po').innerText = d.poRef;
                document.getElementById('g-sup').innerText = d.supplier;
                document.getElementById('g-inv').value = d.invoice;

                const manifestHtml = d.items.map((x, i) => {
                    const itm = allItems.find(z => z.code === x.code) || {};
                    const packSz = parseFloat(itm.packSize || 1);
                    return `
                     <div class="bg-white border-2 border-slate-50 p-6 rounded-[2rem] shadow-sm hover:shadow-xl hover:border-emerald-200 transition-all group itm-row" data-code="${x.code}" data-packsize="${packSz}">
                        <div class="flex justify-between items-start mb-6">
                            <div><div class="font-black text-slate-800 text-base leading-tight">${itm.name || 'Unknown Asset'}</div><div class="text-[10px] text-slate-400 font-mono mt-1">CD: ${x.code}</div></div>
                            <span class="bg-amber-50 text-amber-600 px-3 py-1 rounded-full text-[9px] font-black uppercase tracking-widest border border-amber-100">DRAFT</span>
                        </div>
                        <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
                            <div class="bg-slate-50 p-3 rounded-2xl"><label class="block text-[9px] font-black uppercase text-slate-400 mb-1.5 ml-1">Received (Packs)</label>
                            <input type="number" class="w-full bg-transparent border-none p-0 font-black text-lg text-emerald-600 focus:ring-0 g-qty" value="${x.q}" oninput="calcUnitPrices(this)"></div>
                            <div class="bg-slate-50 p-3 rounded-2xl"><label class="block text-[9px] font-black uppercase text-slate-400 mb-1.5 ml-1">Bonus (Packs)</label>
                            <input type="number" class="w-full bg-transparent border-none p-0 font-black text-lg text-blue-500 focus:ring-0 g-free" value="${x.f}" oninput="calcUnitPrices(this)"></div>
                            <div class="col-span-2 bg-slate-100 p-3 rounded-2xl border border-slate-200"><label class="block text-[9px] font-black uppercase text-slate-400 mb-1.5 ml-1">Batch Expiry</label>
                            <input type="date" class="w-full bg-transparent border-none p-0 font-black text-sm text-slate-700 focus:ring-0 g-exp" value="${x.exp}"></div>
                            <div class="bg-orange-50 p-3 rounded-2xl border border-orange-100"><label class="block text-[9px] font-black uppercase text-orange-400 mb-1.5 ml-1">Pack Cost</label>
                            <input type="number" class="w-full bg-transparent border-none p-0 font-black text-lg text-orange-600 focus:ring-0 g-pcost" value="${x.cost * packSz}" oninput="calcUnitPrices(this)"></div>
                            <div class="bg-emerald-50 p-3 rounded-2xl border border-emerald-100"><label class="block text-[9px] font-black uppercase text-emerald-400 mb-1.5 ml-1">Pack Sell</label>
                            <input type="number" class="w-full bg-transparent border-none p-0 font-black text-lg text-emerald-600 focus:ring-0 g-psell" value="${x.sell * packSz}" oninput="calcUnitPrices(this)"></div>
                            <div class="col-span-2 bg-slate-900/5 p-3 rounded-2xl border border-slate-200 text-center flex justify-around items-center h-full">
                                <div><div class="text-[8px] font-black text-slate-400">Unit Cost</div><div class="font-black text-slate-800 text-xs g-ucost">${x.cost}</div></div>
                                <div><div class="text-[8px] font-black text-slate-400">Unit Sell</div><div class="font-black text-emerald-600 text-xs g-usell">${x.sell}</div></div>
                                <div><div class="text-[8px] font-black text-slate-400">Total Qty</div><div class="font-black text-emerald-600 text-xs g-utot">${(x.q + x.f) * packSz}</div></div>
                            </div>
                        </div>
                     </div>`;
                }).join('');
                document.getElementById('g-items').innerHTML = manifestHtml;
            }, 100);
        };
'''
# Insert before </script>
text = text.replace('        </script>', add_logic + '\n        </script>')

# 4. Modify saveGRNPrep to add Draft button
find_prep = r'''                if \(rcvPacks > 0 && !exp\) return alert\("Batch Compliance Error: Expiry date required for asset " \+ code\);
                if \(rcvPacks > 0\) \{
                    validItems\.push\(\{ code, q: rcvPacks, f: freePacks, exp, cost: uCost, sell: uSell \}\);
                \}
            \}

            if \(validItems\.length === 0\) return alert\("System Notification: No items selected for reception\."\);

            const ref = document\.getElementById\('g-po'\)\.innerText;
            const sup = document\.getElementById\('g-sup'\)\.innerText || document\.getElementById\('g-sup-sel\)'\?\.value;
            window\.tempGRNData = \{ invItems: validItems, invoice: inv, poRef: ref, supplier: sup \};

            confirmAction\("Finalize stock induction for GRN " \+ inv \+ "\?", "saveGRNExec"\);
        \};'''

replace_prep = r'''                if (rcvPacks > 0 && !exp) return alert("Batch Compliance Error: Expiry date required for asset " + code);
                if (rcvPacks > 0) {
                    validItems.push({ code, q: rcvPacks, f: freePacks, exp, cost: uCost, sell: uSell });
                }
            }

            if (validItems.length === 0) return alert("System Notification: No items selected for reception.");

            const ref = document.getElementById('g-po').innerText;
            const sup = document.getElementById('g-sup').innerText || document.getElementById('g-sup-sel')?.value;
            window.tempGRNData = { invItems: validItems, invoice: inv, poRef: ref, supplier: sup, status: '' };

            // UI Enhancement: Dual Authority Confirmation
            openModal("Authorize Selection", `
                <div class="p-6 text-center">
                    <div class="text-4xl mb-4">📝</div>
                    <h3 class="text-lg font-black text-slate-800 uppercase tracking-tight mb-2">GRN Submission Strategy</h3>
                    <p class="text-xs text-slate-400 font-bold mb-6 italic">Choose whether to commit to permanent ledger or save as editable draft.</p>
                </div>`, 
                `<div class="grid grid-cols-2 gap-4 w-full">
                    <button onclick="window.saveGRNWithDraft(true)" class="bg-amber-500 text-white p-4 rounded-2xl font-black text-[10px] uppercase tracking-widest shadow-lg shadow-amber-100">Save Draft</button>
                    <button onclick="window.saveGRNWithDraft(false)" class="bg-emerald-600 text-white p-4 rounded-2xl font-black text-[10px] uppercase tracking-widest shadow-lg shadow-emerald-100">Finalize</button>
                </div>`);
        };

        window.saveGRNWithDraft = async (isDraft) => {
            window.tempGRNData.status = isDraft ? 'DRAFT' : '';
            if (window.activeDraftId) window.tempGRNData.existingId = window.activeDraftId;
            closeModal();
            if(!isDraft) {
               confirmAction("Finalize stock induction for GRN " + window.tempGRNData.invoice + "?", "saveGRNExec");
            } else {
               saveGRNExec(); // Save draft directly
            }
        };'''

text = re.sub(find_prep, replace_prep, text, count=1, flags=re.DOTALL)

# 5. Modify saveGRNExec to handle Draft status and Deletion of old draft
find_exec = r'''        window\.saveGRNExec = async \(\) => \{
            const \{ invItems, invoice, poRef, supplier \} = window\.tempGRNData;
            const id = await generateID\('GRN', 'docs'\);
            const batch = writeBatch\(db\);

            for \(let x of invItems\) \{'''

replace_exec = r'''        window.saveGRNExec = async () => {
            const { invItems, invoice, poRef, supplier, status, existingId } = window.tempGRNData;
            const isDraft = status === 'DRAFT';
            const id = existingId || await generateID('GRN', 'docs');
            const batch = writeBatch(db);

            if (!isDraft) {
                for (let x of invItems) {
                    const qI = query(collection(db, "items"), where("code", "==", x.code));
                    const sI = await getDocs(qI);
                    if (!sI.empty) batch.update(sI.docs[0].ref, { cost: x.cost, sell: x.sell });
                    
                    const stockRef = doc(collection(db, "stocks"));
                    batch.set(stockRef, { itemCode: x.code, loc: session.loc, qty: (x.q + x.f), exp: x.exp, cost: x.cost, sell: x.sell, grn: id, date: new Date().toISOString() });
                    await logHistory(x.code, 'GRN', (x.q + x.f), id, supplier, session.loc);
                }
            }

            const grnRef = doc(db, "docs", id);
            batch.set(grnRef, { docNo: id, type: 'GRN', ref: poRef, invoice, items: invItems, date: new Date().toISOString(), loc: session.loc, status: status || 'COMMITTED', supplier: supplier });

            if (!isDraft && window.tempPOId && window.tempPOId !== 'DIRECT') {
                batch.update(doc(db, "docs", window.tempPOId), { status: 'RECEIVED' });
            }'''

text = re.sub(find_exec, replace_exec, text, count=1, flags=re.DOTALL)

# 6. Fix printGRN items reference (use items or invItems)
find_print = r'''                const rows = d\.items\.map\(\(x, idx\) => \{'''
replace_print = r'''                const rows = (d.items || d.invItems || []).map((x, idx) => {'''

text = re.sub(find_print, replace_print, text, count=1)

with open('main.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(text)

print("GRN Draft and Save improvements applied")
