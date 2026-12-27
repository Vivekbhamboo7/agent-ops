"""Independent exact main-to-#150 projection, offline (not a CI receipt)."""
import argparse
import copy
import hashlib
import importlib.util
import pathlib
import tomllib
from types import ModuleType
import yaml

ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE_WORKFLOW="b9aa61a43ea32b1ed662ad98cc08d1442a3ca4c6"
BASE_CONFIG="f9f99272382916e4bc95f8149fed12cd0ea447cd"
OLD="astral-sh/setup-uv@37802adc94f370d6bfd71619e3f0bf239e1f3b78"
NEW="astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951"
def require(ok,reason):
    if not ok:raise ValueError(reason)
def blob(b):
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
class UniqueLoader(yaml.BaseLoader):
    pass
def mapping(loader,node):
    out={}
    for kn,vn in node.value:
        k=loader.construct_object(kn);require(k not in out,"duplicate YAML key");out[k]=loader.construct_object(vn)
    return out
UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,mapping)
def parse(b):return yaml.load(b,Loader=UniqueLoader)
def normalized(b):return b.replace(b"\r\n",b"\n")
def projection(workflow,config):
    expected=copy.deepcopy(workflow)
    jobs=expected["jobs"]
    affected=[]
    for job,definition in jobs.items():
        for step in definition["steps"]:
            if step.get("uses")==OLD:
                affected.append(job);step["uses"]=NEW
                require(set(step["with"])=={"version","python-version","checksum","enable-cache"},"baseline setup inputs")
                step["with"].update({"require-checksums":"true","download-from-astral-mirror":"false"})
    require(affected==["client","api-database"],"baseline setup scope")
    newconfig=copy.deepcopy(config)
    matches=[entry for entry in newconfig["updates"] if entry["package-ecosystem"]=="github-actions"]
    require(len(matches)==1 and "ignore" not in matches[0] and matches[0]["directory"]=="/","baseline ecosystem scope")
    matches[0]["ignore"]=[{"dependency-name":"astral-sh/setup-uv","update-types":[
        "version-update:semver-major","version-update:semver-minor","version-update:semver-patch"]}]
    return expected,newconfig
def check(workflow,config,expected):
    require((parse(workflow),parse(config))==expected,"outside exact migration projection")

def actual_guard_mutations(workflow):
    # In-memory actual implementation mutants; independent bad witnesses.
    path=ROOT/"verification/build-toolchain/check.py"
    raw=path.read_text()
    spec=importlib.util.spec_from_file_location("check",path)
    original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
    project=tomllib.loads((ROOT/"pyproject.toml").read_text())
    lock=tomllib.loads((ROOT/"uv.lock").read_text())
    original.validate(project,lock,workflow)
    controls=[
        ('"require-checksums":"true"','"require-checksums":step["with"]["require-checksums"]',"require-checksums","false"),
        ('"download-from-astral-mirror":"false"','"download-from-astral-mirror":step["with"]["download-from-astral-mirror"]',"download-from-astral-mirror","true"),
        ('"checksum":expected_checksum','"checksum":step["with"]["checksum"]',"checksum","0"*64),
        ('"enable-cache":"false"','"enable-cache":step["with"]["enable-cache"]',"enable-cache","true"),
        ('{"uses":UV_ACTION,','{"uses":step["uses"],',"uses","astral-sh/setup-uv@v10.4.2"),
    ]
    killed=0
    for old,new,key,value in controls:
        # Restrict the mutation to the exact single validator step line;
        # identical field literals in independent models remain intact.
        lines=raw.splitlines(keepends=True)
        indices=[i for i,line in enumerate(lines) if "setup uv exact" in line and old in line]
        require(len(indices)==1 and lines[indices[0]].count(old)==1,"unique validator mutation anchor")
        i=indices[0];lines[i]=lines[i].replace(old,new)
        mutant=ModuleType("fixture_setup_uv_mutant");mutant.__file__=str(path)
        exec(compile("".join(lines),str(path),"exec"),mutant.__dict__)
        bad=copy.deepcopy(workflow)
        step=next(s for s in bad["jobs"]["client"]["steps"] if s.get("uses")==NEW)
        if key=="uses":step[key]=value
        else:step["with"][key]=value
        try:original.validate(project,lock,bad)
        except ValueError:pass
        else:raise ValueError("invalid witness accepted")
        mutant.validate(project,lock,bad);killed+=1
    require(killed==5,"guard mutants nonvacuity")
    return killed

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--base-workflow",type=pathlib.Path,required=True)
    parser.add_argument("--base-dependabot",type=pathlib.Path,required=True)
    args=parser.parse_args()
    w=args.base_workflow.read_bytes();c=args.base_dependabot.read_bytes()
    require(blob(w)==BASE_WORKFLOW and blob(c)==BASE_CONFIG,"wrong reviewed base blobs")
    expected=projection(parse(w),parse(c))
    actual_w=(ROOT/".github/workflows/ci.yml").read_bytes()
    actual_c=(ROOT/".github/dependabot.yml").read_bytes()
    # Independent complete, exact byte projection (line-ending normalization
    # only for the candidate checkout), not just per-step assertions.
    require(w.count((OLD+" # v7.6.0").encode())==2 and w.count(b"          enable-cache: 'false'\n")==2,"base text anchors")
    projected_w=w.replace((OLD+" # v7.6.0").encode(),(NEW+" # v10.4.2").encode()).replace(
        b"          enable-cache: 'false'\n",b"          enable-cache: 'false'\n          require-checksums: 'true'\n          download-from-astral-mirror: 'false'\n")
    projected_c=c+b'    # Coordinate setup-uv action changes with the exact workflow/verifier pins.\n    # Typed version-update ignores do not suppress security updates.\n    ignore:\n      - dependency-name: "astral-sh/setup-uv"\n        update-types: ["version-update:semver-major", "version-update:semver-minor", "version-update:semver-patch"]\n'
    require(normalized(actual_w)==projected_w and normalized(actual_c)==projected_c,"outside exact byte projection")
    negatives=0
    w=normalized(actual_w);c=normalized(actual_c)
    for encode in (lambda b:b,lambda b:b.replace(b"\n",b"\r\n")):
        check(encode(w),encode(c),expected)
        for bad_w,bad_c in [
            (w.replace(b"require-checksums: 'true'",b"require-checksums: 'false'",1),c),
            (w.replace(b"          require-checksums: 'true'\n",b"",1),c),
            (w.replace(b"download-from-astral-mirror: 'false'",b"download-from-astral-mirror: 'true'",1),c),
            (w.replace(NEW.encode(),OLD.encode(),1),c),
            (w.replace(NEW.encode(),b"astral-sh/setup-uv@v10.4.2",1),c),
            (w.replace(b"ports: ['5432/tcp']",b"ports: ['55432:5432']",1),c),
            (w.replace(b"          require-checksums: 'true'",b"          require-checksums: 'true'\n          require-checksums: 'false'",1),c),
            (w,c.replace(b'"astral-sh/setup-uv"',b'"astral-sh/*"',1)),
            (w,c.replace(b', "version-update:semver-patch"',b"",1)),
            (w,c.replace(b'update-types: ["version-update:semver-major",',b'versions: ["version-update:semver-major",',1)),
            (w,c.replace(b'package-ecosystem: "github-actions"',b'package-ecosystem: "npm"',1)),
            (w,c.replace(b'cronjob: "0 1 * * *"',b'cronjob: "0 2 * * *"',1)),
        ]:
            require((bad_w,bad_c)!=(w,c),"nonvacuous projection control")
            try:check(encode(bad_w),encode(bad_c),expected)
            except ValueError:negatives+=1
            else:raise ValueError("projection control accepted")
    require(negatives==24,"projection control count")
    mutants=actual_guard_mutations(expected[0])
    print(f"Exact workflow/config byte and structured projection; {negatives} LF/CRLF controls refused; {mutants} actual guard mutants killed.")
if __name__=="__main__":main()
