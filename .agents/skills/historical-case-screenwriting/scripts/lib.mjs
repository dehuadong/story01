import fs from "node:fs";
import path from "node:path";
import YAML from "yaml";
export const root=process.cwd();
export const read=f=>fs.readFileSync(path.resolve(root,f),"utf8");
export const exists=f=>fs.existsSync(path.resolve(root,f));
export const parseYaml=f=>YAML.parse(read(f));
export const args=()=>{const o={};for(let i=2;i<process.argv.length;i++){const k=process.argv[i];if(k.startsWith("--"))o[k.slice(2)]=process.argv[++i]??true;}return o;};
export function unitDir(unit=args().unit??"001"){
 const dirs=fs.readdirSync("units",{withFileTypes:true}).filter(x=>x.isDirectory()&&x.name.startsWith(String(unit).padStart(3,"0")+"-")).map(x=>"units/"+x.name);
 if(dirs.length!==1)throw new Error("单元编号 "+unit+" 应匹配一个目录，实际匹配 "+dirs.length);
 return dirs[0]+"/";
}
export function report(name,errors,warnings=[]){errors.forEach(x=>console.error("FAIL  "+x));warnings.forEach(x=>console.warn("WARN  "+x));console.log(name+": "+(errors.length?"FAIL":warnings.length?"PASS WITH WARNING":"PASS")+" ("+errors.length+" errors, "+warnings.length+" warnings)");if(errors.length)process.exitCode=1;}
