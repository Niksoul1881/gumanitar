'use strict';
const {spawnSync}=require('node:child_process');

const python=process.env.GUMANITAR_PYTHON||'python';
for (const [command,args] of [
 [python,['-B','build-vault-routes.py']],
 [python,['-B','build-diagrams.py']],
 [python,['-B','build.py']],
 [process.execPath,['build-covers.cjs']],
 [python,['-B','build-search.py']],
 [python,['-B','build.py']],
]) {
 const result=spawnSync(command,args,{cwd:__dirname,stdio:'inherit'});
 if(result.error)throw result.error;
 if(result.status!==0)process.exit(result.status??1);
}
