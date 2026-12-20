"""Compile and test the five remote rule sets with the installed sing-box."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CORE = os.environ.get("SING_BOX", "sing-box")
BASE = "https://raw.githubusercontent.com/MiChongs/singbox-cn-apps/main/rules/"
CASES = {
    "cn-qqmusic": ("QQMusic.exe", "y.qq.com", "isure.stream.qqmusic.qq.com"),
    "cn-uu-remote": ("GameViewerServer.exe", "uuyc.163.com", "api.nrd.nie.163.com"),
    "cn-qq": ("QQ.exe", "im.qq.com", "nt.qq.com"),
    "cn-wechat": ("Weixin.exe", "wechat.com", "mp.weixin.qq.com"),
    "cn-netease-music": ("cloudmusic.exe", "music.163.com", "m7.music.126.net"),
}


def run(*args):
    output = subprocess.check_output([CORE, "--disable-color", "rule-set", *args], stderr=subprocess.STDOUT)
    return b"match rules." in output


def verify():
    config = json.loads((ROOT / "example.json").read_text(encoding="utf-8"))
    sources = config["route"]["rule_set"]
    tags = [s["tag"] for s in sources]
    assert len(tags) == len(CASES) and set(tags) == set(CASES)
    for section in ["dns", "route"]:
        assert config[section]["rules"][0]["rule_set"] == tags
    with tempfile.TemporaryDirectory() as temp:
        dns = json.loads((ROOT / "qqmusic-dns.example.json").read_text(encoding="utf-8"))
        extra = dns["route"]["rule_set"][0]
        assert extra["type"] == "remote" and extra["format"] == "source"
        assert extra["tag"] == dns["dns"]["rules"][0]["rules"][0]["rule_set"]
        path = ROOT / "rules" / "qqmusic-dns.json"
        assert extra["url"] == BASE + path.name
        run("compile", path, "-o", Path(temp) / "dns.srs")
        for host in ["snowflake.qq.com", "oth.eve.mdt.qq.com"]:
            assert run("match", path, host)
        for host in ["y.qq.com", "u.y.qq.com", "login1.music.qq.com", "x.snowflake.qq.com"]:
            assert not run("match", path, host)
        print("qqmusic-dns OK")
        for source in sources:
            tag = source["tag"]
            path = ROOT / "rules" / (tag + ".json")
            assert source["type"] == "remote" and source["format"] == "source"
            assert source["url"] == BASE + path.name
            process, *domains = CASES[tag]
            rules = json.loads(path.read_text(encoding="utf-8"))["rules"]
            assert process in rules[0]["process_name"]
            assert set(rules[0]) == {"process_name"} and set(rules[1]) == {"domain_suffix"}
            run("compile", path, "-o", Path(temp) / (tag + ".srs"))
            for host in domains:
                assert run("match", path, host), host
            for host in ["qq.com", "163.com", "github.com", domains[0] + ".example.org"]:
                assert not run("match", path, host), host
            print(tag, "OK")


if __name__ == "__main__":
    verify()
