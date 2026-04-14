import sys

with open('main.html', 'r', encoding='utf-8') as f:
    text = f.read()

new_functions = r'''
        window.loadDraftInduction = async (d, dbId) => {
            window.startPOInduction(); 
            setTimeout(async () => {
                const poField = document.getElementById('grn-po');
                if(poField) poField.value = (d.poRef === 'DIRECT' ? '' : d.poRef);
                window.tempPOId = d.poRef === 'DIRECT' ? null : d.poRef;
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
                    return `<div class="bg-white border-2 border-slate-50 p-6 rounded-[2rem] shadow-sm hover:shadow-xl hover:border-emerald-200 transition-all group itm-row" data-code="${x.code}" data-packsize="${packSz}">
                        <div class="flex justify-between items-start mb-6"><div><div class="font-black text-slate-800 text-base leading-tight">${itm.name || 'Asset'}</div><div class="text-[10px] text-slate-400 font-mono mt-1">CD: ${x.code}</div></div><span class="bg-amber-50 text-amber-600 px-3 py-1 rounded-full text-[9px] font-black uppercase tracking-widest border border-amber-100">DRAFT</span></div>
                        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
                            <div class="bg-slate-50 p-3 rounded-2xl"><label class="block text-[9px] font-black text-slate-400 mb-1 ml-1">RCV PACKS</label><input type="number" class="w-full bg-transparent border-none p-0 font-black text-emerald-600 focus:ring-0 g-qty" value="${x.q / packSz}" oninput="calcUnitPrices(this)"></div>
                            <div class="bg-slate-50 p-3 rounded-2xl"><label class="block text-[9px] font-black text-slate-400 mb-1 ml-1">BONUS PACKS</label><input type="number" class="w-full bg-transparent border-none p-0 font-black text-blue-500 focus:ring-0 g-free" value="${(x.f || 0) / packSz}" oninput="calcUnitPrices(this)"></div>
                            <div class="col-span-2 bg-slate-50 p-3 rounded-2xl border border-slate-200"><label class="block text-[9px] font-black text-slate-400 mb-1 ml-1">EXPIRY</label><input type="date" class="w-full bg-transparent border-none p-0 font-black text-sm text-slate-700 focus:ring-0 g-exp" value="${x.exp}"></div>
                            <div class="bg-orange-50 p-3 rounded-2xl"><label class="block text-[9px] font-black text-orange-400 mb-1 ml-1">PK COST</label><input type="number" class="w-full bg-transparent border-none p-0 font-black text-orange-600 focus:ring-0 g-pcost" value="${x.cost * packSz}" oninput="calcUnitPrices(this)"></div>
                            <div class="bg-emerald-50 p-3 rounded-2xl"><label class="block text-[9px] font-black text-emerald-400 mb-1 ml-1">PK SELL</label><input type="number" class="w-full bg-transparent border-none p-0 font-black text-emerald-600 focus:ring-0 g-psell" value="${(x.sell || 0) * packSz}" oninput="calcUnitPrices(this)"></div>
                            <div class="col-span-2 text-center flex justify-around items-center h-full"><div><div class="text-[8px] font-black opacity-30">U. COST</div><div class="font-black text-xs g-ucost">${x.cost}</div></div><div><div class="text-[8px] font-black opacity-30">U. SELL</div><div class="font-black text-xs g-usell">${x.sell || 0}</div></div><div><div class="text-[8px] font-black opacity-30">TOTAL</div><div class="font-black text-xs g-utot">${x.q + (x.f || 0)}</div></div></div>
                        </div></div>`;
                }).join('');
                document.getElementById('g-items').innerHTML = manifestHtml;
            }, 500);
        };

        window.goToGRNFromPO = (poNo) => {
            window.startPOInduction();
            setTimeout(() => {
                const f = document.getElementById('grn-po');
                if(f) { f.value = poNo; window.loadGRNFromPO(); }
            }, 300);
        };
'''

if 'window.loadDraftInduction' not in text:
    text = text.replace('        </script>', new_functions + '\n        </script>')

with open('main.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(text)

print("Final cleanup applied successfully")
