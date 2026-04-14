import sys

with open('main.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# find_start and find_end are patterns to match
start_line = -1
end_line = -1

for i, line in enumerate(lines):
    if 'async function loadGRN()' in line and start_line == -1:
        start_line = i
    if 'window.syncGRNPendingOrders = async () => {' in line:
        end_line = i

if start_line != -1 and end_line != -1:
    new_load_grn = r'''        async function loadGRN() {
            const raw = await getDocs(query(collection(db, "docs"), where("type", "==", "GRN"), where("loc", "==", session.loc)));
            const allDocs = raw.docs.sort((a, b) => new Date(b.data().date) - new Date(a.data().date));
            
            const historyDocs = allDocs.filter(d => d.data().status !== 'DRAFT');
            const draftDocs = allDocs.filter(d => d.data().status === 'DRAFT');

            document.getElementById('app').innerHTML = `
                <div class="animate-fade space-y-8">
                    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
                        <div class="col-span-1 md:col-span-2 card p-8 bg-emerald-600 text-white shadow-2xl relative overflow-hidden">
                            <h3 class="text-4xl font-black italic tracking-tighter mb-2">Reception Logistics</h3>
                            <p class="text-[11px] font-black uppercase opacity-60 tracking-widest">Stock Induction Center</p>
                        </div>
                        <div class="card p-6 bg-white border-2 border-slate-100 flex flex-col justify-center">
                            <div class="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-1">Total Records</div>
                            <div class="text-3xl font-black text-emerald-600">${historyDocs.length}</div>
                        </div>
                        <div class="card p-6 bg-slate-900 border-2 border-slate-900 flex flex-col justify-center text-white">
                            <button onclick="createGRN()" class="w-full group flex flex-col items-center gap-2">
                                <div class="w-12 h-12 bg-white/10 rounded-full flex items-center justify-center text-2xl group-hover:bg-emerald-500 transition-all">+</div>
                                <span class="text-[10px] font-black uppercase tracking-widest">New GRN</span>
                            </button>
                        </div>
                    </div>

                    ${draftDocs.length > 0 ? `
                        <div class="space-y-4">
                            <h4 class="font-black text-[10px] uppercase text-amber-600 tracking-[0.3em] italic flex items-center gap-2">
                                <span class="w-2 h-2 rounded-full bg-amber-500 animate-pulse"></span>
                                Draft Manifests
                            </h4>
                            <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                                ${draftDocs.map(d => `<div onclick="viewOldGRN('${d.id}')" class="card p-5 bg-white border-2 border-amber-100 hover:border-amber-400 cursor-pointer transition-all shadow-sm">
                                    <div class="flex justify-between items-center mb-2">
                                        <div class="font-black text-xs text-amber-600 font-mono">${d.data().docNo}</div>
                                        <div class="text-[8px] font-black bg-amber-50 px-2 py-1 rounded text-amber-500 uppercase">DRAFT</div>
                                    </div>
                                    <div class="text-[10px] font-black text-slate-700 uppercase mb-1">${d.data().supplier}</div>
                                    <div class="text-[9px] text-slate-400 font-bold">INV: ${d.data().invoice}</div>
                                </div>`).join('')}
                            </div>
                        </div>
                    ` : ''}

                    <div id="grn-pending-po" class="space-y-4">
                         <div class="flex items-center justify-between px-2">
                             <h4 class="font-black text-[10px] uppercase text-emerald-600 tracking-widest italic flex items-center gap-2">Authorized POs Awaiting Reception</h4>
                         </div>
                         <div id="grn-waiting-ledger" class="grid grid-cols-1 md:grid-cols-3 gap-4">
                             <div class="col-span-full py-12 text-center bg-white border-2 border-dashed border-slate-100 rounded-[2rem] text-slate-300 italic text-[10px] uppercase font-black tracking-widest animate-pulse">Syncing...</div>
                         </div>
                    </div>

                    <div class="flex flex-col md:flex-row justify-between items-center gap-6">
                        <div class="flex gap-1 p-1 bg-slate-200/50 rounded-xl">
                            <button onclick="window.filterGRNList('ALL')" class="grn-f-btn bg-emerald-600 text-white px-5 py-2 rounded-lg text-[10px] font-black uppercase tracking-widest transition-all">All History</button>
                            <button onclick="window.filterGRNList('PO')" class="grn-f-btn px-5 py-2 rounded-lg text-[10px] font-black uppercase tracking-widest transition-all text-slate-500">PO Linked</button>
                        </div>
                        <div class="flex bg-white p-2 border-2 border-slate-100 rounded-2xl items-center">
                            <input id="grn-find" placeholder="Search Document / INV..." class="border-none bg-transparent px-4 py-2 text-sm w-48 focus:ring-0 font-bold text-slate-700">
                            <button onclick="viewOldGRNByNo()" class="bg-slate-900 text-white px-5 py-2.5 rounded-xl font-black text-[10px] uppercase tracking-widest hover:bg-emerald-600 transition shadow-lg">Scan</button>
                        </div>
                    </div>

                    <div class="card overflow-hidden border border-slate-200 shadow-sm bg-white rounded-[2rem]">
                        <table class="w-full text-left" id="grn-table">
                            <thead class="bg-slate-50 border-b border-slate-100 uppercase text-[10px] font-black text-slate-400 tracking-widest">
                                <tr><th class="p-6">GRN Reference</th><th class="p-6">Traceability</th><th class="p-6">Invoice</th><th class="p-6">Date</th><th class="p-6 text-right">Actions</th></tr>
                            </thead>
                            <tbody class="divide-y divide-slate-50">
                                ${historyDocs.map(d => {
                                    const data = d.data();
                                    const isPO = data.poRef && data.poRef !== 'DIRECT';
                                    return `<tr class="hover:bg-slate-50/50 transition-colors group grn-row" data-type="${isPO ? 'PO' : 'DIRECT'}">
                                        <td class="p-6"><div class="font-black text-emerald-600 text-base font-mono">${data.docNo}</div></td>
                                        <td class="p-6 text-xs font-black text-slate-700 font-mono">${data.poRef || 'DIRECT'}</td>
                                        <td class="p-6"><div class="text-xs font-black text-slate-800 uppercase">${data.invoice}</div><div class="text-[9px] font-black text-slate-400 uppercase">${data.supplier}</div></td>
                                        <td class="p-6 text-xs font-bold text-slate-500 font-mono">${new Date(data.date).toLocaleDateString()}</td>
                                        <td class="p-6 text-right"><button onclick="viewOldGRN('${d.id}')" class="hover:bg-slate-900 hover:text-white p-3 rounded-xl transition-all">Audit Details</button></td>
                                    </tr>`;
                                }).join('')}
                            </tbody>
                        </table>
                    </div>
                </div>`;
            window.syncGRNPendingOrders();
        }
'''
    lines[start_line:end_line] = [new_load_grn]

# Clean up saveGRNExec and saveGRNPrep mess
# Re-finding line numbers after the first replacement might be tricky, so I'll do all in one go.

with open('main.html', 'w', encoding='utf-8', newline='\n') as f:
    f.writelines(lines)

print("GRN load overhaul applied")
