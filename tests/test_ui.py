import subprocess
from pathlib import Path


def run_js(body):
    source = Path('ui.js').read_text() if Path('ui.js').exists() else ''
    subprocess.run(['node', '--input-type=module'], text=True, check=True,
                   input="import assert from 'node:assert/strict';\n" + source + '\n' + body)


def test_bars():
    run_js('''
    const h=(tag,props,...kids)=>({tag,props,kids});
    let selected;
    const chart=bars(h,[{label:'a',kwh:null},{label:'b',kwh:2,vnd:7000,sec:10}],1,i=>selected=i);
    assert.equal(chart.kids.length,2);
    assert.match(chart.kids[0].props['aria-label'],/Chưa có mẫu/);
    chart.kids[1].props.onClick(); assert.equal(selected,1);
    assert.equal(chart.kids[1].props['aria-pressed'],true);
    ''')


def test_panel():
    run_js('''
    const h=(tag,p,...kids)=>({tag,kids});
    const r={label:'2026-02-01',kwh:null,vnd:null};
    const tree=panel(h,{today:r,current:r,week:[r],months:[]},'week',0,()=>{},()=>{},()=>{});
    const text=JSON.stringify(tree);
    for(const s of ['Chưa đặt','7 ngày','Chưa có mẫu','Tạm tính tháng','Ước tính']) assert.ok(text.includes(s));
    ''')


def test_month_rollover():
    run_js('''
    const h=(tag,p,...kids)=>({tag,p,kids});
    const r={label:'2026-02-01',kwh:null,vnd:null};
    const tree=panel(h,{today:r,current:r,month:[r],months:[]},'month',30,()=>{},()=>{},()=>{});
    const chart=tree.kids.find(x=>x?.p?.className==='eb-bars');
    assert.equal(chart.kids[0].p['aria-pressed'],true);
    ''')


def test_hosts(tmp_path):
    import sys
    subprocess.run([sys.executable,'build.py',str(tmp_path)],check=True)
    for file, token in [('desktop/plugin.js','sidebar.nav'),('dashboard/dist/index.js','/api/plugins/electric-dashboard')]:
        text = (tmp_path/file).read_text()
        assert token in text and '/summary' in text and '/rate' in text
        subprocess.run(['node','--input-type=module','--check'],input=text,text=True,check=True)
