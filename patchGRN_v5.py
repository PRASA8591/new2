import sys

with open('main.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# find_start and find_end are patterns to match
start_line = -1
end_line = -1

for i, line in enumerate(lines):
    if 'window.saveGRNPrep = () => {' in line:
        start_line = i
    if 'window.viewOldGRN = async (id) => {' in line:
        # We want to replace until the end of viewOldGRN
        end_line = i

if start_line != -1 and end_line != -1:
    # Find the closing of viewOldGRN - looking for the next };
    actual_end = -1
    for j in range(end_line, len(lines)):
        if '};' in lines[j]:
            actual_end = j + 1
            break
    
    if actual_end != -1:
        new_code = r'''        window.saveGRNPrep = () => {
            const inv = document.getElementById('g-inv').value;
            if (!inv) return alert("System Notification: Supplier invoice reference required.");

            const rows = document.querySelectorAll('#g-items > div');
            const validItems = [];

            for (let r of rows) {
                const code = r.dataset.code;
                const ps = parseFloat(r.dataset.packsize || 1);
                const rcvPacks = parseFloat(r.querySelector('.g-qty').value) || 0;
                const freePacks = parseFloat(r.querySelector('.g-free').value) || 0;
                const exp = r.querySelector('.g-exp').value;
                const costPack = parseFloat(r.querySelector('.g-pcost').value) || 0;
                const sellPack = parseFloat(r.querySelector('.g-psell').value) || 0;

                const uCost = ps > 0 ? (costPack / ps) : 0;
                const uSell = ps > 0 ? (sellPack / ps) : 0;

                if (rcvPacks > 0 && !exp) return alert("Batch Compliance Error: Expiry date required for " + code);
                if (rcvPacks > 0) validItems.push({ code, q: rcvPacks * ps, f: freePacks * ps, exp, cost: uCost, sell: uSell });
            }

            if (validItems.length === 0) return alert("System Notification: No items selected for reception.");

            const ref = document.getElementById('g-po').innerText;
            const sup = document.getElementById('g-sup').innerText;
            window.tempGRNData = { invItems: validItems, invoice: inv, poRef: ref, supplier: sup };

            openModal("Authorize Selection", `
                <div class="p-6 text-center">
                    <div class="text-4xl mb-4">📝</div>
                    <h3 class="text-lg font-black text-slate-800 uppercase tracking-tight mb-2">GRN Submission</h3>
                    <p class="text-xs text-slate-400 font-bold mb-6 italic">Commit to ledger or save as editable draft.</p>
                </div>`, 
                `<div class="grid grid-cols-2 gap-4 w-full">
                    <button onclick="window.saveGRNWithDraft(true)" class="bg-amber-500 text-white p-4 rounded-2xl font-black text-[10px] uppercase tracking-widest">Save Draft</button>
                    <button onclick="window.saveGRNWithDraft(false)" class="bg-emerald-600 text-white p-4 rounded-2xl font-black text-[10px] uppercase tracking-widest">Finalize</button>
                </div>`);
        };

        window.saveGRNWithDraft = async (isDraft) => {
            window.tempGRNData.status = isDraft ? 'DRAFT' : 'COMMITTED';
            if (window.activeDraftId) window.tempGRNData.existingId = window.activeDraftId;
            closeModal();
            if(!isDraft) confirmAction("Finalize stock induction for GRN " + window.tempGRNData.invoice + "?", "saveGRNExec");
            else saveGRNExec();
        };

        window.saveGRNExec = async () => {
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
            batch.set(grnRef, { docNo: id, type: 'GRN', ref: poRef, invoice, items: invItems, date: new Date().toISOString(), loc: session.loc, status: status, supplier: supplier });

            if (!isDraft && window.tempPOId && window.tempPOId !== 'DIRECT') {
                batch.update(doc(db, "docs", window.tempPOId), { status: 'RECEIVED' });
            }

            await batch.commit();
            loadGRN();
            showCreatedDoc(id, 'Goods Induction Note (GRN)');
            setTimeout(() => { if(!isDraft) window.viewOldGRN(id); }, 800);
            window.activeDraftId = null;
        };

        window.viewOldGRN = async (id) => {
            const dSnap = await getDoc(doc(db, "docs", id));
            const d = dSnap.data();
            
            if (d.status === 'DRAFT') {
                closeModal();
                await window.loadDraftInduction(d, id);
                return;
            }

            const rows = (d.items || d.invItems || []).map(x => `
                <tr class="border-b border-slate-100 group hover:bg-emerald-50/50 transition-all">
                    <td class="p-4 font-black text-slate-700 font-mono text-xs">${x.code}</td>
                    <td class="p-4 text-center"><div class="font-black text-slate-800 text-sm">${x.q}</div><div class="text-[9px] text-slate-400 font-bold uppercase">Main</div></td>
                    <td class="p-4 text-center"><div class="font-black text-blue-500 text-sm">${x.f || 0}</div><div class="text-[9px] text-slate-400 font-bold uppercase">Bonus</div></td>
                    <td class="p-4 text-center font-bold text-rose-500 text-xs font-mono">${x.exp}</td>
                    <td class="p-4 text-right font-black text-slate-800 text-xs">${formatCurrency(x.cost)}</td>
                </tr>`).join('');

            openModal(`Reception Audit: ${d.docNo}`, `
                <div class="space-y-6">
                    <div class="grid grid-cols-4 gap-4">
                        <div class="bg-slate-50 p-4 rounded-3xl border border-slate-200"><div class="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1">Invoice</div><div class="font-black text-slate-800 text-xs font-mono">${d.invoice}</div></div>
                        <div class="bg-slate-50 p-4 rounded-3xl border border-slate-200"><div class="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1">PO Link</div><div class="font-black text-indigo-600 text-xs font-mono">${d.ref || 'DIRECT'}</div></div>
                        <div class="bg-emerald-50 p-4 rounded-3xl border border-emerald-100 text-right"><div class="text-[9px] font-black text-emerald-400 uppercase tracking-widest mb-1">Status</div><div class="font-black text-emerald-600 text-[10px] uppercase tracking-widest">${d.status || 'COMMITTED'}</div></div>
                        <div class="bg-slate-50 p-4 rounded-3xl border border-slate-200 text-right"><div class="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1">Date</div><div class="font-black text-slate-800 text-xs">${new Date(d.date).toLocaleDateString()}</div></div>
                    </div>
                    <div class="border border-slate-200 rounded-[2rem] overflow-hidden shadow-sm"><table class="w-full text-left">
                    <thead class="bg-slate-50 text-[10px] font-black uppercase text-slate-400 border-b border-slate-100 tracking-widest"><tr><th class="p-4">CD</th><th class="p-4 text-center">Qty</th><th class="p-4 text-center">Free</th><th class="p-4 text-center">Expiry</th><th class="p-4 text-right">Cost</th></tr></thead>
                    <tbody>${rows}</tbody></table></div>
                </div>`, 
                `<div class="flex gap-4 w-full">
                    <button onclick="printGRN('${id}')" class="flex-1 bg-slate-900 text-white py-4 rounded-2xl font-black text-[10px] uppercase tracking-widest hover:bg-emerald-600 transition shadow-xl">Reprint Document</button>
                    <button onclick="closeModal()" class="px-8 bg-slate-100 text-slate-500 py-4 rounded-2xl font-black text-[10px] uppercase tracking-widest hover:bg-slate-200 transition">Close</button>
                </div>`);
        };
'''
        lines[start_line:actual_end] = [new_code]

with open('main.html', 'w', encoding='utf-8', newline='\n') as f:
    f.writelines(lines)

print("Unified GRN logic applied")
