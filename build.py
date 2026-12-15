from pathlib import Path
import sys

root = Path(sys.argv[1])
ui = Path('ui.js').read_text()
outputs = {
    'desktop/plugin.js': '''import * as R from 'react';
import {host} from '@hermes/plugin-sdk';
''' + ui + '''
const path='/electric-dashboard', label='Điện năng';
export default {id:'electric-dashboard',name:label,defaultEnabled:true,register(ctx){
  const Page=page(R,(p,o)=>ctx.rest(p,o));
  ctx.registerMany([
    {id:'page',area:'routes',title:label,order:91,data:{path},render:()=>R.createElement(Page)},
    {id:'nav',area:'sidebar.nav',order:91,data:{path,label,codicon:'graph'}},
    {id:'open',area:'palette',order:91,data:{id:'electric-dashboard.open',label,keywords:['electric','điện'],run:()=>host.navigate(path)}}
  ]);
}};
''',
    'dashboard/dist/index.js': '(()=>{\n' + ui + '''
const sdk=window.__HERMES_PLUGIN_SDK__, reg=window.__HERMES_PLUGINS__??={};
const Page=page(sdk.React??window.React,(p,o)=>sdk.fetchJSON('/api/plugins/electric-dashboard'+p,
  o.body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(o.body)}:{}));
reg.register?.('electric-dashboard',Page);reg['electric-dashboard']=Page;
})();
'''
}
for name, text in outputs.items():
    path = root/name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
