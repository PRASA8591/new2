import re

with open('main.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update loadDirectStock with search and confirm popup
find_ds = r'''        async function loadDirectStock\(\) \{
            const snap = await getDocs\(collection\(db, "items"\)\);
            const items = snap\.docs\.map\(d => d\.data\(\)\);
            
            document\.getElementById\('app'\)\.innerHTML = `
                <div class="flex flex-col items-center justify-center p-4">
                    <div class="w-full max-w-lg bg-white rounded-2xl shadow-\[0_2px_15px_-3px_rgba\(0,0,0,0\.07\),0_10px_20px_-2px_rgba\(0,0,0,0\.04\)\] overflow-hidden border border-slate-100 p-8 pt-10">
                        <h2 class="text-\[22px\] font-bold text-slate-700 tracking-tight mb-8">Direct Stock Entry</h2>
                        
                        <div class="space-y-6">
                            <div>
                                <label class="block text-\[11px\] font-black uppercase text-slate-400 tracking-wider mb-2">Item Name</label>
                                <select id="da-i" class="w-full p-3.5 bg-white border border-slate-200 rounded-lg text-sm text-slate-700 font-medium focus:outline-none focus:border-blue-500 hover:border-slate-300 transition-colors appearance-none cursor-pointer">
                                    <option value="" disabled selected>Select Item</option>
                                    \$\{items\.map\(d => `<option value="\$\{d\.code\}">\$\{d\.name\}</option>`\)\.join\(''\)\}
                                </select>
                            </div>
                            
                            <div>
                                <label class="block text-\[11px\] font-black uppercase text-slate-400 tracking-wider mb-2">Quantity</label>
                                <input id="da-q" type="number" placeholder="Enter Qty" class="w-full p-3.5 bg-white border border-slate-200 rounded-lg text-sm text-slate-700 font-medium focus:outline-none focus:border-blue-500 hover:border-slate-300 transition-colors placeholder:text-slate-400">
                            </div>
                            
                            <div>
                                <label class="block text-\[11px\] font-black uppercase text-slate-400 tracking-wider mb-2">Expiry Date</label>
                                <input id="da-e" type="date" placeholder="dd/mm/yyyy" class="w-full p-3.5 bg-white border border-slate-200 rounded-lg text-sm text-slate-500 font-medium focus:outline-none focus:border-blue-500 hover:border-slate-300 transition-colors cursor-pointer block style-date-picker">
                            </div>
                        </div>
                        
                        <div class="mt-8">
                            <button onclick="window\.saveDAExec\(\)" class="w-full bg-\[#2563eb\] hover:bg-blue-700 text-white py-3.5 rounded-lg font-bold text-\[15px\] transition-colors active:transform active:scale-\[0\.99\] shadow-md shadow-blue-500/20">
                                Add Stock
                            </button>
                        </div>
                    </div>
                </div>
            `;
        \}'''

replace_ds = r'''        async function loadDirectStock() {
            const snap = await getDocs(collection(db, "items"));
            const items = snap.docs.map(d => d.data());
            
            document.getElementById('app').innerHTML = `
                <div class="flex flex-col items-center justify-center p-4">
                    <div class="w-full max-w-lg bg-white rounded-2xl shadow-[0_2px_15px_-3px_rgba(0,0,0,0.07),0_10px_20px_-2px_rgba(0,0,0,0.04)] overflow-hidden border border-slate-100 p-8 pt-10">
                        <h2 class="text-[22px] font-bold text-slate-700 tracking-tight mb-8">Direct Stock Entry</h2>
                        
                        <div class="space-y-6">
                            <div>
                                <label class="block text-[11px] font-black uppercase text-slate-400 tracking-wider mb-2">Search Product</label>
                                <input type="text" id="da-search" placeholder="Type to filter products..." class="w-full p-3 bg-slate-50 border border-slate-100 rounded-t-lg text-sm focus:outline-none" oninput="window.filterDAItems()">
                                <select id="da-i" class="w-full p-3.5 bg-white border border-slate-200 rounded-b-lg text-sm text-slate-700 font-medium focus:outline-none focus:border-blue-500 hover:border-slate-300 transition-colors appearance-none cursor-pointer">
                                    <option value="" disabled selected>Select Item</option>
                                    ${items.map(d => `<option value="${d.code}">${d.name} (${d.code})</option>`).join('')}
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
                            <button onclick="window.saveDAPrep()" class="w-full bg-[#2563eb] hover:bg-blue-700 text-white py-3.5 rounded-lg font-bold text-[15px] transition-colors active:transform active:scale-[0.99] shadow-md shadow-blue-500/20">
                                Add Stock
                            </button>
                        </div>
                    </div>
                </div>
            `;

            window.filterDAItems = () => {
                const s = document.getElementById('da-search').value.toLowerCase();
                const sel = document.getElementById('da-i');
                Array.from(sel.options).forEach(opt => {
                    if(!opt.value) return;
                    opt.hidden = !opt.text.toLowerCase().includes(s);
                });
            };
        }
        
        window.saveDAPrep = () => {
            const i = document.getElementById('da-i').value;
            const q = parseFloat(document.getElementById('da-q').value) || 0;
            const e = document.getElementById('da-e').value;
            if (!i || q <= 0 || !e) return alert("Select Item, Valid Qty & Expiry");
            confirmAction("Confirm Direct Stock Adjustment?", "saveDAExec");
        };'''

text = re.sub(find_ds, replace_ds, text, count=1, flags=re.DOTALL)

with open('main.html', 'w', encoding='utf-8', newline='\n') as f:
    f.write(text)

print("Direct Stock changes applied")
