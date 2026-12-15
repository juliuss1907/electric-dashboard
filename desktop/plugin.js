import * as R from 'react';
import {host} from '@hermes/plugin-sdk';
const fmt=(n,u)=>n==null?'—':n.toLocaleString('vi-VN',{maximumFractionDigits:u==='W'?1:5})+' '+u;
function detail(r){
  return r.label+' · '+(r.kwh==null?'Chưa có mẫu':
    `${fmt(r.kwh,'kWh')} · ${fmt(r.vnd,'đ')} · ${fmt(r.sec,'giây có mẫu')}`);
}
function bars(h,rows,active,pick){
  const max=Math.max(0.000001,...rows.map(r=>r.kwh??0));
  return h('div',{className:'eb-bars'},...rows.map((r,i)=>{
    const height=r.kwh==null?0:100*r.kwh/max;
    return h('button',{key:r.label,title:detail(r),'aria-label':detail(r),
      'aria-pressed':i===active,onClick:()=>pick(i)},
      h('svg',{viewBox:'0 0 20 100',preserveAspectRatio:'none','aria-hidden':true},
        h('rect',{x:2,y:100-height,width:16,height,fill:'currentColor'})),
      h('span',null,r.label.slice(-2)));
  }));
}
function panel(h,d,period,index,setPeriod,pick,save){
  const rows=d[period];
  const i=rows[index] ? index : Math.max(0,rows.findLastIndex(r=>r.kwh!=null));
  const items=[['Công suất gần nhất',fmt(d.watts,'W')],['Hôm nay',fmt(d.today.kwh,'kWh')],
    ['Tạm tính hôm nay',fmt(d.today.vnd,'đ')],['Tháng này',fmt(d.current.kwh,'kWh')],
    ['Tạm tính tháng',fmt(d.current.vnd,'đ')],['Đơn giá',d.rate?fmt(d.rate,'đ/kWh'):'Chưa đặt']];
  return h('section',{className:'eb'},h('style',null,css),h('h1',null,'Điện năng'),
    h('p',null,'Ước tính CPU + GPU + nền ',fmt(d.base,'W'),' · ',
      d.watts==null?'Chưa có mẫu mới · ':'',d.ts?new Date(d.ts*1000).toLocaleString('vi-VN',{timeZone:'Asia/Ho_Chi_Minh'}):'Đang chờ bộ thu'),
    h('div',{className:'eb-grid'},...items.map(([k,v])=>h('div',{key:k},k,h('strong',null,v)))),
    h('h2',null,'Điện năng theo ',period==='day'?'giờ':'ngày',' (kWh)'),
    ...Object.entries({day:'Hôm nay',week:'7 ngày',month:'Tháng này'}).map(([k,v])=>
      h('button',{key:k,'aria-pressed':period===k,onClick:()=>setPeriod(k)},v)),
    bars(h,rows,i,pick),h('small',null,'Đỉnh: ', rows.some(r=>r.kwh!=null)?fmt(Math.max(...rows.map(r=>r.kwh??0)),'kWh'):'—',' · Cột trống: chưa có mẫu'),h('p',{'aria-live':'polite'},detail(rows[i])),
    h('form',{onSubmit:e=>{e.preventDefault();save(Number(e.currentTarget.elements.rate.value))}},
      h('label',null,'Đơn giá (đ/kWh) ',h('input',{name:'rate',type:'number',required:true,
        min:1,max:1000000,step:1,key:d.rate,defaultValue:d.rate??''})),h('button',null,'Lưu giá'),
      h('p',null,'Giá mới tính lại tất cả các tháng. Chỉ tính khoảng có mẫu, kể cả khi dùng pin.')),
    h('h2',null,'Hóa đơn tạm tính'),d.months.length?d.months.map(r=>h('p',{key:r.label},detail(r))):'Chưa có mẫu');
}

const css=`
.eb{--line:var(--ui-border-subtle,color-mix(in srgb,currentColor 18%,transparent));--ink:var(--ui-accent,light-dark(#00735b,#55dabe));font-size:14px;line-height:1.55;padding:clamp(10px,3vw,32px);font-variant-numeric:tabular-nums;overflow-wrap:anywhere;user-select:text;overflow:auto;max-height:100%;box-sizing:border-box;container-type:inline-size}
.eb h1,.eb h2,.eb p{margin:0 0 12px}.eb h1{font-size:24px;letter-spacing:-.03em;font-weight:650}.eb h2{margin-top:24px;font-size:16px;font-weight:600}.eb p,.eb small{color:var(--ui-text-secondary,inherit);font-size:13px}
.eb-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:18px}
.eb-grid>div,.eb form{background:var(--ui-bg-elevated,var(--card,transparent));border:1px solid var(--line);padding:16px;border-radius:9px;font-size:13px}
.eb strong{display:block;font-weight:600;font-size:clamp(18px,3.5cqw,25px);letter-spacing:-.03em;margin-top:4px}.eb-grid>div:first-child strong,.eb-grid>div:nth-child(5) strong{color:var(--ink)}
.eb button,.eb input{font:inherit;color:inherit;background:transparent;border:1px solid var(--line);padding:5px 10px;margin:3px;max-width:100%;border-radius:6px;box-sizing:border-box}
.eb form{margin-top:20px}.eb form p{margin:8px 0 0}.eb button{cursor:pointer}.eb button[aria-pressed=true],.eb form button{border-color:var(--ink);background:color-mix(in srgb,var(--ink) 12%,transparent)}
.eb button:focus-visible,.eb input:focus-visible{outline:2px solid currentColor;outline-offset:2px}
.eb-bars{display:flex;overflow-x:auto;padding:8px 4px;margin:10px 0;background:repeating-linear-gradient(to bottom,transparent 0 35px,var(--line) 35px 36px)}
.eb-bars button{flex:1 0 28px;padding:0;margin:2px;border:1px solid transparent;font-size:12px;min-width:0}.eb-bars button:hover{border-color:currentColor}.eb-bars svg{height:144px;width:100%;max-width:70px;display:block;margin:auto;color:var(--ink)}
@container(max-width:640px){.eb-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@container(max-width:365px){.eb-grid{grid-template-columns:1fr}}`;
function page(R,rest){
  const h=R.createElement;
  return function Electric(){
    const [data,set]=R.useState(null), [error,warn]=R.useState('');
    const [period,choose]=R.useState('week'), [index,pick]=R.useState(null);
    const [rev,reload]=R.useState(0);
    R.useEffect(()=>{
      let stop=false,timer;
      async function read(){
        try{const d=await rest('/summary',{});if(!stop){set(d);warn('')}}
        catch{if(!stop){set(null);warn('Không đọc được dữ liệu. Sẽ thử lại.')}}
        if(!stop)timer=setTimeout(read,10000);
      }
      read();return ()=>{stop=true;clearTimeout(timer)};
    },[rev]);
    async function save(rate){
      try{await rest('/rate',{method:'POST',body:{rate}});reload(n=>n+1)}
      catch{window.alert('Không lưu được đơn giá. Hãy kiểm tra lại.')}
    }
    return data?panel(h,data,period,index,k=>{choose(k);pick(null)},pick,save):
      h('p',{role:'status'},error||'Đang tải điện năng…');
  };
}

const path='/electric-dashboard', label='Điện năng';
export default {id:'electric-dashboard',name:label,defaultEnabled:true,register(ctx){
  const Page=page(R,(p,o)=>ctx.rest(p,o));
  ctx.registerMany([
    {id:'page',area:'routes',title:label,order:91,data:{path},render:()=>R.createElement(Page)},
    {id:'nav',area:'sidebar.nav',order:91,data:{path,label,codicon:'graph'}},
    {id:'open',area:'palette',order:91,data:{id:'electric-dashboard.open',label,keywords:['electric','điện'],run:()=>host.navigate(path)}}
  ]);
}};
