#!/usr/bin/env python3
"""Runs the built ./marrow on made-up transcripts and checks that nothing is lost, repeated or stale.

    blood build marrow.main -o ./marrow && python3 tests/indexing.py
"""
import concurrent.futures, fcntl, json, os, shutil, subprocess, sys, tempfile, time

BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "marrow")
STAMP = "2026-12-01T10:00:00.000Z"


class Box:
    """A Marrow home and one Claude folder, thrown away afterwards."""

    def __init__(self, dir):
        self.home, self.src = f"{dir}/home", f"{dir}/src/-tmp-demo"
        os.makedirs(self.home), os.makedirs(self.src)
        self.roots([("me", "claude", f"{dir}/src")])
        open(f"{self.home}/ignore", "w").write("oldsearch\n")

    def roots(self, rows):
        open(f"{self.home}/roots", "w").write("".join("\t".join(r) + "\n" for r in rows))

    def run(self, *args, code=0):
        env = {"PATH": "/usr/bin:/bin", "HOME": self.home, "MARROW_HOME": self.home}
        r = subprocess.run([BIN, *args], env=env, capture_output=True, text=True, timeout=60)
        assert r.returncode == code, f"{args} exited {r.returncode}: {r.stderr}"
        return r.stdout + (r.stderr if code else "")

    def hits(self, *words):
        return json.loads(self.run(*words, "--json"))

    def segments(self):
        return [f"{self.home}/segments/{n}" for n in sorted(os.listdir(f"{self.home}/segments"))]

    def file(self, name="a"):
        return f"{self.src}/{name}.jsonl"


def said(text, role="user", session="a"):
    return json.dumps({"type": role, "sessionId": session, "cwd": "/tmp/demo", "entrypoint": "cli", "timestamp": STAMP,
                       "message": {"role": role, "content": text if role == "user" else [{"type": "text", "text": text}]}}) + "\n"


def call(id, command, session="a"):
    return json.dumps({"type": "assistant", "sessionId": session, "cwd": "/tmp/demo", "timestamp": STAMP, "message": {
        "role": "assistant", "content": [{"type": "tool_use", "id": id, "name": "Bash", "input": {"command": command}}]}}) + "\n"


def reply(id, text, session="a"):
    return json.dumps({"type": "user", "sessionId": session, "cwd": "/tmp/demo", "timestamp": STAMP, "message": {
        "role": "user", "content": [{"type": "tool_result", "tool_use_id": id, "content": text}]}}) + "\n"


def write(path, text, mode="w"):
    with open(path, mode) as f:
        f.write(text)


def pack(path):
    subprocess.run(["zstd", "-q", "-f", path, "-o", path + ".zst"], check=True)


def unrelated_folders_survive(b):
    write(b.file(), said("the walrus"))
    for name in ("sentinel", "s1", "store"):
        os.makedirs(f"{b.home}/{name}")
    b.run("index"), write(b.file(), said("another line"), "a"), b.run("index")
    for name in ("sentinel", "s1", "store"):
        assert os.path.isdir(f"{b.home}/{name}"), f"{name} was removed"


def a_filter_that_leaves_nothing_is_dropped(b):
    write(b.file(), said("the walrus sings at noon"))
    out = b.run("walrus", "noon", "--project", "zoo")
    assert out.startswith("Nothing in folders named zoo. From all projects:\n1. ") and "walrus sings" in out, out
    out = b.run("walrus", "noon", "--until", "2026-01-01", "--mine")
    assert out.startswith("Nothing in those days. From all time:\n") and "walrus sings" in out, out
    assert "From all" not in b.run("walrus", "noon", "--project", "demo")
    out = b.run("badger", "--project", "zoo", "--days", "3")
    assert out.startswith("Nothing found."), out
    assert b.hits("walrus", "--project", "zoo") == [], "scripts get what they asked for"


def the_list_of_one_project_goes_back_to_its_start(b):
    write(b.file(), said("the walrus sings").replace("2026-12-01", "2025-03-01"))
    assert "walrus" not in b.run("list") and "walrus" in b.run("list", "--project", "demo")


def same_length_rewrite_is_read_again(b):
    write(b.file(), said("the walrus sings"))
    assert b.hits("walrus")
    time.sleep(0.01), write(b.file(), said("the badger sings"))
    assert b.hits("badger"), "new text missing"
    assert not b.hits("walrus"), "old text still found"


def longer_rewrite_is_read_again(b):
    write(b.file(), said("the walrus sings"))
    assert b.hits("walrus")
    write(b.file(), said("the badger sings") + said("and the heron dances"))
    assert b.hits("badger") and b.hits("heron") and not b.hits("walrus")


def shorter_rewrite_is_read_again(b):
    write(b.file(), said("the walrus sings") + said("and the heron dances"))
    assert b.hits("walrus")
    write(b.file(), said("the badger"))
    assert b.hits("badger") and not b.hits("walrus") and not b.hits("heron")


def append_reads_only_new_lines(b):
    write(b.file(), said("the walrus sings"))
    b.run("index"), write(b.file(), said("the badger sings"), "a")
    out = b.run("index")
    assert " 1 " in f" {out} ", out
    assert b.hits("badger") and b.hits("walrus")


def unfinished_line_waits(b):
    line = said("the badger sings")
    write(b.file(), said("the walrus sings") + line[:60])
    assert b.hits("walrus") and not b.hits("badger")
    write(b.file(), line[60:], "a")
    assert len(b.hits("badger")) == 1


def plain_and_packed_twins_count_once(b):
    write(b.file(), said("the walrus sings")), pack(b.file())
    b.run("index")
    assert b.run("show", "a").count("you: the walrus sings") == 1, b.run("show", "a")
    os.remove(b.file())
    assert b.hits("walrus") and b.run("show", "a").count("you: the walrus sings") == 1


def packed_then_grown_is_read_once(b):
    write(b.file(), said("the walrus sings")), pack(b.file()), os.remove(b.file())
    assert b.hits("walrus")
    write(b.file(), said("the walrus sings") + said("the badger sings")), pack(b.file()), os.remove(b.file())
    assert b.hits("badger") and b.run("show", "a").count("you: the walrus sings") == 1


def cut_off_packed_file_is_reported(b):
    write(b.file(), "".join(said(f"walrus number {n}") for n in range(400))), pack(b.file()), os.remove(b.file())
    whole = open(b.file() + ".zst", "rb").read()
    with open(b.file() + ".zst", "wb") as f:
        f.write(whole[:-3])
    out = b.run("index")
    assert " 1 files failed" in out, f"not reported: {out}"
    with open(b.file() + ".zst", "wb") as f:
        f.write(whole)
    b.run("index")
    assert b.run("show", "a", "--around", "1000").count("walrus number 399") == 1


def failed_rewrite_keeps_the_old_text(b):
    write(b.file(), said("the walrus sings")), pack(b.file()), os.remove(b.file())
    assert b.hits("walrus")
    write(b.file(), said("the badger sings") * 300), pack(b.file()), os.remove(b.file())
    data = open(b.file() + ".zst", "rb").read()
    with open(b.file() + ".zst", "wb") as f:
        f.write(data[:9])
    assert b.hits("walrus"), "the last good text was dropped"


def ignored_search_split_across_runs(b):
    write(b.file(), said("please look") + call("t1", "oldsearch walrus") + call("t2", "ls heron"))
    b.run("index"), write(b.file(), reply("t2", "heron.txt") + reply("t1", "walrus everywhere"), "a")
    assert b.hits("heron")
    assert not b.hits("walrus"), "the result of an earlier search was kept"


def same_name_in_two_accounts(b):
    other = b.src.replace("/src/", "/src2/")
    os.makedirs(other)
    b.roots([("me", "claude", os.path.dirname(b.src)), ("work", "claude", os.path.dirname(other))])
    write(b.file(), said("the walrus sings")), write(f"{other}/a.jsonl", said("the badger sings"))
    assert b.hits("walrus") and b.hits("badger")


def lines_stay_in_order_after_many_small_runs(b):
    for n in range(14):
        write(b.file(), said(f"walrus step{n:02}"), "a"), b.run("index")
    text = b.run("show", "a", "--around", "1000")
    order = [text.index(f"step{n:02}") for n in range(14)]
    assert order == sorted(order), order
    assert all(b.hits(f"step{n:02}") for n in range(14))


def searches_during_refreshes_never_fail(b):
    write(b.file("base"), said("the walrus sings", session="base"))
    b.run("index")

    def add(n):
        write(b.file(f"n{n}"), said(f"walrus {n}", session=f"n{n}"))
        return bool(b.hits("walrus"))

    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        assert all(pool.map(add, range(60)))
    b.run("index")
    for n in (0, 30, 59):
        assert [r["session"] for r in b.hits(f'"walrus {n}"')] == [f"n{n}"], n


def damaged_segment_is_repaired_and_the_rest_kept(b):
    write(b.file("gone"), said("the walrus sings", session="gone")), b.run("index"), os.remove(b.file("gone"))
    kept = b.segments()
    write(b.file("here"), said("the badger sings", session="here")), b.run("index")
    broken = [p for p in b.segments() if p not in kept]
    assert len(broken) == 1
    with open(broken[0], "r+b") as f:
        f.truncate(40)
    assert b.hits("badger"), "not repaired"
    assert b.hits("walrus"), "text of a deleted transcript was lost"
    os.remove(b.segments()[-1])
    assert b.hits("badger") and b.run("show", "here").count("you: the badger sings") == 1


def fresh_reads_again_and_keeps_deleted(b):
    write(b.file("gone"), said("the walrus sings", session="gone")), write(b.file("here"), said("the badger sings", session="here"))
    b.run("index"), os.remove(b.file("gone")), b.run("index", "--fresh")
    assert b.run("show", "gone").count("you: the walrus sings") == 1
    assert b.run("show", "here").count("you: the badger sings") == 1


def reading_again_leaves_no_stale_copies(b):
    write(b.file(), "".join(said(f"walrus {n} {n * 7919} {n * 104729}") for n in range(3000)))
    b.run("index")
    size = sum(os.path.getsize(p) for p in b.segments())
    for _ in range(3):
        b.run("index", "--fresh")
    assert sum(os.path.getsize(p) for p in b.segments()) < size * 1.2


def index_of_another_version_is_left_alone(b):
    write(b.file(), said("the walrus sings")), b.run("index")
    text, kept = open(f"{b.home}/catalog").read(), b.segments()
    write(f"{b.home}/catalog", "marrow 999\n" + text.split("\n", 1)[1])
    said_so = b.run("walrus", code=1)
    assert "newer version" in said_so and "marrow index --fresh" in said_so, said_so
    assert b.segments() == kept
    write(f"{b.home}/catalog", text)
    assert b.hits("walrus")


def dates_far_back(b):
    write(b.file(), said("the walrus sings"))
    for args in (("--days", "99999"), ("--since", "4999m"), ("--since", "1970-01-01"), ("--days", "18446744073709551615")):
        assert b.hits("walrus", *args), args
    b.run("list", "--days", "99999")


def work_in_a_folder_named_like_a_search_command(b):
    write(b.file(), call("t1", "cd ~/dev/oldsearch && build badger") + call("t2", "HOMEDIR=/x timeout 30 oldsearch walrus")
          + call("t3", "for q in a; do oldsearch heron; done") + call("t4", "echo hi | /usr/bin/oldsearch lemur"))
    assert b.hits("badger")
    assert not b.hits("walrus") and not b.hits("heron") and not b.hits("lemur")


def only_my_words(b):
    write(b.file(), said("the walrus sings") + said("the walrus answer", role="assistant"))
    assert "answer" not in b.run("walrus", "--mine")


def underscores_and_quotes(b):
    write(b.file(), said("set retry_policy_max to nine in the badger file") + said("nothing about it"))
    assert b.hits("retry policy") and b.hits("retry_policy_max") and b.hits('"retry_policy_max to nine"') and b.hits('"olicy_max to nin"')
    assert not b.hits('"nine to retry_policy_max"')
    write(b.file("whole"), said("create the walrus phase now", session="whole")), write(b.file("cut"), said("create the walrus phase2 now", session="cut"))
    assert len(b.hits('"create the walrus phase"')) == 2


def archive(b, name, text, at=1_700_000_000, packed=False):
    """A copy of a transcript in a folder laid out like the home folder."""
    path = f"{b.home}/unpacked/src/-tmp-demo/{name}.jsonl"
    os.makedirs(os.path.dirname(path), exist_ok=True), write(path, text)
    if packed:
        pack(path), os.remove(path)
        path += ".zst"
    os.utime(path, (at, at))
    return f"{b.home}/unpacked"


def under_home(b):
    b.src = f"{b.home}/src/-tmp-demo"
    os.makedirs(b.src), b.roots([("me", "claude", f"{b.home}/src")])


def import_adds_only_what_is_missing(b):
    under_home(b), write(b.file("here"), said("the walrus sings", session="here")), b.run("index")
    archive(b, "here", said("the walrus sings", session="here"))
    dir = archive(b, "old", said("the badger sings", session="old"), packed=True)
    assert "2 transcripts, 1 of them new" in b.run("import", dir)
    assert "2 transcripts, 0 of them new" in b.run("import", dir)
    hit = b.hits("badger")[0]
    assert hit["path"] == b.file("old") + ".zst", hit["path"]
    assert b.run("show", "here").count("you: the walrus sings") == 1 and b.run("show", "old").count("you: the badger sings") == 1
    write(b.file("old"), said("the badger sings", session="old") + said("a heron too", session="old"))
    assert b.hits("heron") and b.run("show", "old").count("you: the badger sings") == 1


def import_takes_the_newer_state_of_a_gone_transcript(b):
    under_home(b)
    one, two = said("the badger sings", session="old"), said("a heron too", session="old")
    for text, at, new in ((one, 1000, 1), (one + two, 2000, 1), (one, 1500, 0)):
        assert f"{new} of them new" in b.run("import", archive(b, "old", text, at)), (at, new)
    out = b.run("show", "old")
    assert out.count("you: the badger sings") == 1 and out.count("you: a heron too") == 1, out


def import_brings_back_text_a_damaged_segment_lost(b):
    under_home(b), write(b.file("here"), said("the walrus sings", session="here")), b.run("index")
    dir = archive(b, "old", said("the badger sings", session="old"))
    b.run("import", dir), [os.remove(p) for p in b.segments()]
    assert b.hits("walrus") and not b.hits("badger")
    b.run("import", dir)
    assert b.hits("badger") and b.run("show", "old").count("you: the badger sings") == 1


def oldest_codex_format(b):
    b.roots([("me", "codex", b.src)])
    rows = [{"id": "abc", "timestamp": STAMP, "instructions": None}, {"record_type": "state"},
            {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "<environment_context>\n  <cwd>/tmp/dev/demo</cwd>\n</environment_context>"}]},
            {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "find the walrus"}]},
            {"type": "function_call", "name": "shell", "call_id": "c1", "arguments": "{\"command\":[\"ls\",\"heron\"]}"},
            {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "the badger has it"}]}]
    write(b.file("rollout-1"), "".join(json.dumps(r) + "\n" for r in rows))
    hit = b.hits("badger")[0]
    assert hit["session"] == "abc" and hit["project"] == "demo" and hit["to"] == 1796119200, hit
    assert b.hits("walrus", "--mine") and b.hits("heron") and not b.hits("environment")


def list_takes_dates_and_account(b):
    b.roots([("me", "claude", b.src)])
    write(b.file("old"), said("the walrus sings", session="0ld00000").replace(STAMP, "2026-10-01T10:00:00Z")), write(b.file("new"), said("the badger sings", session="new00000"))
    out = b.run("list", "--until", "2026-10-02")
    assert "walrus" in out and "badger" not in out, out
    out = b.run("list", "--since", "2026-10-02")
    assert "badger" in out and "walrus" not in out, out
    assert "badger" in b.run("list", "--since", "2026-10-02", "--account", "me")
    assert "there are: me" in b.run("list", "--account", "other", code=1)


def files_lists_every_transcript(b):
    write(b.file("a"), said("the walrus sings")), write(b.file("b"), said("the badger sings", session="b"))
    rows = [json.loads(l) for l in b.run("files").splitlines()]
    assert {r["path"] for r in rows} == {b.file("a"), b.file("b")}
    assert all(r["complete"] and r["size"] == os.path.getsize(r["path"]) and r["modified"] == os.stat(r["path"]).st_mtime_ns for r in rows), rows


def new_folder_in_a_quiet_one_is_noticed(b):
    deep = f"{b.src}/quiet"
    os.makedirs(deep), write(b.file(), said("the walrus sings"))
    os.utime(deep, (1, 1)), b.run("index"), b.run("index")
    os.makedirs(f"{deep}/subagents"), write(f"{deep}/subagents/agent-x.jsonl", said("the badger sings"))
    assert b.hits("badger")


def unreadable_folder_is_reported(b):
    write(b.file(), said("the walrus sings")), os.makedirs(f"{b.src}/shut")
    write(f"{b.src}/shut/x.jsonl", said("the badger sings"))
    assert b.hits("badger")
    os.chmod(f"{b.src}/shut", 0)
    try:
        env = {"HOME": b.home, "MARROW_HOME": b.home}
        r = subprocess.run([BIN, "badger"], env=env, capture_output=True, text=True)
        assert f"could not read {b.src}/shut," in r.stderr and "badger" in r.stdout, r
    finally:
        os.chmod(f"{b.src}/shut", 0o700)


def many_folders(b):
    for n in range(150):
        os.makedirs(f"{b.src}/p{n}/subagents"), write(f"{b.src}/p{n}/s{n}.jsonl", said(f"walrus number{n}", session=f"s{n}"))
        write(f"{b.src}/p{n}/subagents/agent-{n}.jsonl", said(f"badger number{n}", session=f"s{n}"))
    assert " 300 files" in b.run("index")
    write(f"{b.src}/p77/subagents/agent-77.jsonl", said("late heron", session="s77"), "a")
    assert " 1 files" in b.run("index") and b.hits("heron")


def odd_input(b):
    write(b.file(), "not json\n\n{}\n[]\n" + said("the walrus sings") + '{"type":"user","message":5}\n' + said("naïve – “quoted” 🎉 badger"))
    assert b.hits("walrus") and b.hits("quoted") and b.hits("badger")
    write(b.file("empty"), "")
    b.run("index")


def row(**fields):
    return json.dumps({"sessionId": "a", "cwd": "/tmp/demo", "entrypoint": "cli", "timestamp": STAMP, **fields}) + "\n"


def queued(text, origin="human", mode="prompt"):
    note = {"type": "queued_command", "prompt": text, "commandMode": mode}
    return row(type="attachment", attachment={**note, "origin": {"kind": origin}} if origin else note)


def messages_sent_while_the_agent_worked(b):
    write(b.file(), said("the walrus sings") + queued("use the heron instead") + queued([{"type": "text", "text": "and two plovers"}])
          + queued("an older badger", origin=None) + queued("from the otter session", origin="peer")
          + queued("<task-notification>the newt finished</task-notification>", "task-notification", "task-notification"))
    for mine in ("heron", "plovers", "badger"):
        assert "Nothing" not in b.run(mine, "--mine"), mine
    assert b.hits("otter") and "Nothing" in b.run("otter", "--mine")
    assert not b.hits("newt")


def text_after_a_slash_command(b):
    write(b.file(), said("<command-message>plan</command-message>\n<command-name>/plan</command-name>\n<command-args>move the walrus north</command-args>")
          + said("<command-name>/model</command-name>\n<command-args>heron</command-args>"))
    assert "/plan move the walrus north" in b.run("walrus", "--mine")
    assert not b.hits("heron"), "a setting is not a request"


def answered(content, answers, notes=None):
    return row(type="user", message={"role": "user", "content": [{"type": "tool_result", "tool_use_id": "q", "content": content}]},
               toolUseResult={"questions": [], "answers": answers, "annotations": notes or {}})


def answers_to_questions_are_kept_whole(b):
    long = "Should the walrus " + "really " * 80 + "stay?"
    write(b.file(), said("hello") + answered("", {long: "Send it \"north\""}, {long: {"notes": "but keep the heron"}})
          + answered("The user answered: " + "x" * 900, {"Which bird?": "The plover"}))
    out = b.run("walrus north", "--mine")
    assert "Send it" in out and "north" in out, out
    assert "heron" in b.run("show", "a", "2") and "Nothing" not in b.run("plover", "--mine")
    assert not b.hits("xxxx")


def reason_for_turning_a_tool_down(b):
    no = "The user doesn't want to proceed with this tool use. The tool use was rejected."
    write(b.file(), said("hello") + call("c1", "rm nest") + reply("c1", no + " To tell you how to proceed, the user said:\nleave the walrus nest alone\n\nNote: The user's next message may differ")
          + reply("c2", no))
    out = b.run("walrus", "--mine")
    assert "leave the walrus nest alone" in out and "Note" not in out, out


def codex(*items):
    head = {"timestamp": STAMP, "type": "session_meta", "payload": {"id": "0199-codex-one", "cwd": "/tmp/demo"}}
    return "".join(json.dumps(x) + "\n" for x in [head] + [{"timestamp": STAMP, "type": "response_item", "payload": i} for i in items])


def codex_message_behind_an_added_block(b):
    b.roots([("me", "codex", b.src)])
    write(b.file(), codex({"type": "message", "role": "user", "content": [
        {"type": "input_text", "text": "<environment_context>the newt</environment_context>"}, {"type": "input_text", "text": "count the walrus"}]}))
    out = b.run("walrus", "--mine")
    assert "count the walrus" in out and "newt" not in out, out


def nested_tool_input_is_kept_as_text(b):
    edits = [{"old_string": "x" * 5000, "new_string": "say \"walrus\"\tnow"}, {"old_string": "a", "new_string": "the heron"}]
    write(b.file(), said("hello") + row(type="assistant", message={"role": "assistant", "content": [
        {"type": "tool_use", "id": "e", "name": "MultiEdit", "input": {"file_path": "/tmp/a", "edits": edits, "port": 8123}}]}))
    assert b.hits("heron") and b.hits("walrus")
    assert "port=8123" in b.run("show", "a", "2")


def old_codex_output_is_unwrapped(b):
    b.roots([("me", "codex", b.src)])
    text = json.dumps({"output": "start\n" + "filler\n" * 90 + "3 walrus tests failed\n" + "filler\n" * 90, "metadata": {"exit_code": 1}})
    write(b.file(), codex({"type": "function_call_output", "call_id": "c", "output": text}))
    assert b.hits("walrus"), "the telling line was not seen"


def keys_never_reach_the_index(b):
    key = "ghp_" + "Zq7" * 12
    for k, text in enumerate((f"walrus {'x' * 400} {key}{' ' * (150 - 36)}", f"walrus {'y ' * 65}{key} {'z ' * 300}", f"walrus {'x ' * 200}\nerror {'w ' * 92}{key}\n{'z ' * 300}")):
        write(b.file(f"s{k}"), said("hello", session=f"s{k}") + reply("c", text, session=f"s{k}"))
    write(b.file("t"), said("the heron", session="t") + row(type="custom-title", customTitle=f"use {key}"))
    b.run("index")
    for k in range(3):
        out = b.run("show", f"s{k}", "2")
        assert "walrus" in out and "Zq7" not in out, (k, out)
    assert "Zq7" not in open(f"{b.home}/catalog").read()


def long_words_are_found(b):
    digest = "9c56cc51b374c3ba189210d5b6d4bf57790d351c96c47c02190ecf1e430635ab"
    write(b.file(), said(f"the walrus is {digest}") + said("nothing here"))
    assert b.hits(digest) and b.hits(f'"{digest}"') and not b.hits(digest[:30] + "0" * 34)


def half_written_rewrite_keeps_the_old_text(b):
    write(b.file(), said("the walrus sings"))
    b.run("index"), write(b.file(), '{"type":"user",'), b.run("index")
    assert b.hits("walrus")
    write(b.file(), said("the badger")), b.run("index")
    assert b.hits("badger") and not b.hits("walrus")


def middle_of_a_long_file_changed(b):
    around = said("left " * 1100), said("right " * 1100)
    write(b.file(), around[0] + said("the walrus") + around[1])
    assert b.hits("walrus")
    time.sleep(0.01), write(b.file(), around[0] + said("the badger") + around[1])
    assert b.hits("badger") and not b.hits("walrus")


def any_changed_byte_is_noticed(b):
    write(b.file(), said("the walrus sings"))
    b.run("index")
    for at in (-1, -20, -70, 3):
        path, = b.segments()
        data = bytearray(open(path, "rb").read())
        data[at] ^= 1
        open(path, "wb").write(data)
        b.run("index")
        assert b.hits("walrus"), at


def same_id_in_two_accounts(b):
    other = f"{b.home}/other/-tmp-demo"
    os.makedirs(other)
    b.roots([("me", "claude", os.path.dirname(b.src)), ("work", "claude", os.path.dirname(other))])
    write(b.file(), said("the walrus sings", session="sharedid")), write(f"{other}/a.jsonl", said("the walrus dances", session="sharedid"))
    rows = b.hits("walrus")
    assert sorted(r["id"] for r in rows) == ["me/sharedid", "work/sharedid"], rows
    assert "dances" in b.run("show", "work/sharedid", "1") and "sings" in b.run("show", "me/sharedid")
    assert "work/sharedid" in b.run("show", "sharedid", code=1)
    assert "me/sharedid" in b.run("list", "--since", "2026-11-01")


def nothing_later_than_the_last_day_asked_for(b):
    later = said("the heron came").replace("2026-12-01", "2026-12-05").replace('"user"', '"assistant"')
    write(b.file(), said("the walrus sings") + later)
    assert "heron" in b.run("walrus") and "heron" not in b.run("walrus", "--until", "2026-12-02")


def own_session_and_its_helpers_are_left_out(b):
    write(b.file("abc"), said("the walrus", session="abc")), write(b.file("agent-x"), said("the heron", session="abc").replace("{", '{"agentId": "x", ', 1))
    env = {"PATH": "/usr/bin:/bin", "HOME": b.home, "MARROW_HOME": b.home, "CLAUDE_CODE_SESSION_ID": "abc"}
    for word in ("walrus", "heron"):
        ask = lambda *more: json.loads(subprocess.run([BIN, word, "--json", *more], env=env, capture_output=True, text=True).stdout)
        assert not ask() and len(ask("--own")) == 1, word


def raw_never_shows_another_session(b):
    write(b.file(), said("the walrus", session="first")), b.run("index")
    time.sleep(0.01), write(b.file(), said("the badger", session="other"))
    assert "badger" not in b.run("raw", "first", "1", code=1) and "badger" in b.run("raw", "other", "1")


def quotations_match_inside_words(b):
    write(b.file(), said("retry_policy_max and nothing else"))
    for k in range(45):
        write(b.file(f"w{k}"), said("create the walrus phase", session=f"w{k}"))
    write(b.file("cut"), said("precreate the walrus phase2", session="cut"))
    assert b.hits('"olicy_max"') and b.hits('"olic"') and not b.hits('"olicy max"')
    found = {r["session"] for r in b.hits('"create the walrus phase"', "--limit", "60")}
    assert len(found) == 46 and "cut" in found, len(found)
    assert not b.hits('"the walrus create"')


def a_quoted_word_means_that_word(b):
    write(b.file(), said("the art of it")), write(b.file("b"), said("a new start", session="b"))
    assert [r["session"] for r in b.hits('"art"')] == ["a"]


def every_typed_message_counts(b):
    write(b.file(), "".join(said(f"walrus number{k:02d}") for k in range(12)) + said("walrus number03"))
    out = b.run("walrus", "--mine")
    assert all(out.count(f"number{k:02d}") == 1 for k in range(12)), out


def passage_shows_the_form_that_matched(b):
    write(b.file(), said("hay " * 400 + "the walrus was failing " + "hay " * 400))
    assert "failing" in b.hits("failed")[0]["passages"][0]["text"]


def limits_of_nothing_are_refused(b):
    write(b.file(), said("the walrus"))
    b.run("walrus-x", "--limit", "0", code=1)


def agy_step(kind, content="", **more):
    return json.dumps({"step_index": 0, "source": "MODEL", "type": kind, "status": "DONE", "created_at": "2026-12-01T10:00:00Z", "content": content, **more}) + "\n"


def agy_conversations(b):
    brain = f"{b.home}/agy/brain"
    b.roots([("me", "agy", brain)])
    for id, ask in (("aaaa1111-typed", "count the walrus"), ("bbbb2222-script", "count the badger")):
        os.makedirs(f"{brain}/{id}/.system_generated/logs"), os.makedirs(f"{brain}/{id}/scratch")
        write(f"{brain}/{id}/.system_generated/logs/transcript_full.jsonl", agy_step("USER_INPUT", f"<USER_REQUEST>\n{ask}\n</USER_REQUEST>\n<ADDITIONAL_METADATA>newt</ADDITIONAL_METADATA>")
              + agy_step("PLANNER_RESPONSE", "I will look for herons", tool_calls=[{"name": "run_command", "args": {"CommandLine": "ls nest", "Cwd": "/tmp/dev/zoo"}}])
              + agy_step("GENERIC", "Created At: 1\nCompleted At: 2\nplover missing", exit_code=2)
              + agy_step("PLANNER_RESPONSE", "", tool_calls=[{"name": "run_command", "args": {"CommandLine": "marrow otter"}}]) + agy_step("GENERIC", "an otter from history")
              + agy_step("SYSTEM_MESSAGE", "newt"))
        write(f"{brain}/{id}/scratch/x.jsonl", said("the newt"))
    write(f"{b.home}/agy/history.jsonl", json.dumps({"display": "count the walrus", "workspace": "/tmp/dev/pond"}) + "\n")
    assert "count the walrus" in b.run("walrus", "--mine") and "Nothing" in b.run("badger", "--mine")
    one, = b.hits("walrus")
    assert (one["agent"], one["session"], one["project"]) == ("agy", "aaaa1111-typed", "pond"), one
    assert b.hits("badger")[0]["project"] == "zoo" and len(b.hits("herons")) == 2
    out = b.run("show", "aaaa1111", "3")
    assert "[error] plover missing" in out and "Created At" not in out, out
    assert not b.hits("newt") and not b.hits("otter")
    write(f"{brain}/aaaa1111-typed/.system_generated/logs/transcript_full.jsonl", agy_step("PLANNER_RESPONSE", "the puffin"), "a")
    assert b.hits("puffin")


def searching_inside_one_session(b):
    write(b.file(), "".join(said(f"walrus number{k}") + said(f"heron {k}", "assistant") for k in range(20)))
    write(b.file("b"), said("walrus elsewhere", session="b"))
    out = b.run("walrus", "--session", "a", "--limit", "15")
    assert out.count("number") >= 15 and "elsewhere" not in out, out
    env = {"PATH": "/usr/bin:/bin", "HOME": b.home, "MARROW_HOME": b.home, "CLAUDE_CODE_SESSION_ID": "b"}
    own = subprocess.run([BIN, "walrus", "--session", "this"], env=env, capture_output=True, text=True).stdout
    assert "elsewhere" in own and "number" not in own, own
    b.run("walrus", "--session", "this", code=1), b.run("walrus", "--session", "nosuch", code=1)


def searching_only_commands(b):
    write(b.file(), said("the walrus") + call("c1", "feed --walrus 3") + reply("c1", "walrus fed"))
    out = b.run("walrus", "--commands")
    assert "feed --walrus 3" in out and "fed" not in out and "the walrus" not in out, out


def outline_of_a_long_session_stays_short(b):
    write(b.file(), "".join(said(f"request{k} " + "walrus " * 200) + said(f"answer{k} " + "heron " * 200, "assistant") for k in range(400)))
    out = b.run("show", "a")
    assert len(out) < 18_000 and "request0 " in out and "request399" in out and "answer399" in out and "more; find them" in out, len(out)
    write(b.file("b"), said("request " + "walrus " * 60 + "end", session="b"))
    assert "walrus end" in b.run("show", "b"), "a short session is not cut"


def odd_call_ids(b):
    write(b.file(), said("hello") + call("one\ttwo\nthree four", "oldsearch walrus"))
    b.run("index"), write(b.file(), reply("one\ttwo\nthree four", "a walrus was here") + said("the heron"), "a")
    assert b.hits("heron") and not b.hits("walrus")


def codex_session(meta, *lines):
    """A Codex transcript with this opening line; each other line is a kind and its payload."""
    return "".join(json.dumps({"timestamp": STAMP, "type": t, "payload": p}) + "\n" for t, p in [("session_meta", dict(cwd="/tmp/demo", **meta))] + list(lines))


def turn(id):
    return ("turn_context", {"turn_id": id})


def typed(text):
    return ("response_item", {"type": "message", "role": "user", "content": [{"type": "input_text", "text": text}]})


FIRST, SECOND, THIRD = "019d6b85-5b51-7d30-a701-d5c108fef99e", "019d6fe2-4cd3-7d21-b716-23449db223ca", "019d6fe3-aaaa-7d21-b716-23449db223ca"


def history_copied_from_another_session_is_left_out(b):
    b.roots([("me", "codex", b.src)])
    write(b.file("one"), codex_session({"id": FIRST}, turn(FIRST), typed("count the walrus")))
    write(b.file("two"), codex_session({"id": SECOND, "forked_from_id": FIRST}, turn(FIRST), typed("count the walrus"), turn(THIRD), typed("now the heron")))
    assert [h["session"] for h in b.hits("walrus")] == [FIRST], b.hits("walrus")
    assert len(b.hits("heron")) == 1


def a_fork_that_copies_nothing_is_kept_whole(b):
    b.roots([("me", "codex", b.src)])
    write(b.file(), codex_session({"id": SECOND, "forked_from_id": FIRST}, typed("count the walrus"), turn(THIRD), typed("now the heron")))
    assert b.hits("walrus") and b.hits("heron")


def older_codex_subagents_belong_to_their_parent(b):
    b.roots([("me", "codex", b.src)])
    write(b.file("one"), codex_session({"id": FIRST, "session_id": FIRST}, typed("count the walrus")))
    write(b.file("two"), codex_session({"id": SECOND, "session_id": SECOND, "source": {"subagent": {"thread_spawn": {"parent_thread_id": FIRST}}}}, typed("look for the heron")))
    assert b.hits("walrus")[0]["session"] == b.hits("heron")[0]["session"] == FIRST
    assert not b.hits("heron", "--mine") and b.hits("walrus", "--mine")


def sessions_started_by_programs_hold_no_typed_text(b):
    b.roots([("me", "codex", b.src)])
    for n, meta in enumerate([{"originator": "repoprompt"}, {"source": "exec"}, {"source": {"subagent": "review"}}]):
        write(b.file(f"f{n}"), codex_session(dict(id=f"{FIRST[:-1]}{n}", **meta), typed(f"count walrus number{n}")))
        assert b.hits(f"number{n}") and not b.hits(f"number{n}", "--mine"), meta


def what_an_app_puts_before_a_request_is_left_out(b):
    b.roots([("me", "codex", b.src)])
    write(b.file(), codex_session({"id": FIRST}, typed("# Context from my IDE setup:\n\n## Open tabs:\n- newt.ts\n\n## My request for Codex:\ncount the walrus\n"),
                                  typed("\n<in-app-browser-context source=\"x\">\nthe badger page\n</in-app-browser-context>\n\n## My request:\nnow the heron"),
                                  typed("# My plan\nask an otter\n## My request:\nis kept")))
    out = b.run("walrus", "heron", "otter", "--mine")
    assert "count the walrus" in out and "now the heron" in out and "ask an otter" in out, out
    assert not b.hits("newt") and not b.hits("badger")


def replies_to_codex_questions_are_typed_text(b):
    b.roots([("me", "codex", b.src)])
    reply = [{"answer": "Only the walrus", "question": "Which animals should I count?", "questionItemId": "x"}]
    write(b.file(), codex_session({"id": FIRST}, typed(f"<send_user_message_question_reply>\n{json.dumps(reply)}\n</send_user_message_question_reply>")))
    out = b.run("walrus", "--mine")
    assert "Answered: Only the walrus" in out and "Which animals" in out and "questionItemId" not in out, out


def what_scripts_type_into_agy_is_not_typed_text(b):
    brain = f"{os.path.dirname(b.src)}/brain"
    b.roots([("me", "agy", brain)])
    entries = [f"Your whole job is written in /tmp/runs/{n}/prompt.md and nowhere else, walrus" for n in range(9)] + ["count the walrus by the river before the heron arrives, then tell me how many"]
    for n, text in enumerate(entries):
        os.makedirs(f"{brain}/c{n}/.system_generated/logs")
        write(f"{brain}/c{n}/.system_generated/logs/transcript_full.jsonl", json.dumps({"type": "USER_INPUT", "created_at": STAMP, "content": f"<USER_REQUEST>\n{text}\n</USER_REQUEST>"}) + "\n")
    write(f"{os.path.dirname(b.src)}/history.jsonl", "".join(json.dumps({"display": t, "conversationId": f"c{n}", "workspace": "/tmp/demo"}) + "\n" for n, t in enumerate(entries)))
    out = b.run("walrus", "--mine", "--limit", "20")
    assert "by the river" in out and "whole job" not in out, out
    assert len(b.hits("walrus", "--limit", "20")) == 10


def commands_the_person_ran_are_commands(b):
    write(b.file(), said("<bash-input> walrus --count 3</bash-input>"))
    assert "walrus --count 3" in b.run("walrus", "--commands") and not b.hits("walrus", "--mine")


def an_index_of_another_version_is_set_aside_when_asked(b):
    write(b.file("a"), said("the walrus sings")), write(b.file("b"), said("the badger sings", session="b")), b.run("index")
    text, kept = open(f"{b.home}/catalog").read(), [os.path.basename(p) for p in b.segments()]
    os.remove(b.file("b"))
    write(f"{b.home}/catalog", "marrow 3\n" + text.split("\n", 1)[1])
    assert "1 of its transcripts are gone" in b.run("walrus", code=1)
    b.run("index", "--fresh")
    assert b.hits("walrus") and not b.hits("badger")
    old = f"{b.home}/old-3"
    assert sorted(os.listdir(f"{old}/segments")) == kept and os.path.exists(f"{old}/roots") and os.path.exists(f"{b.home}/roots")
    write(f"{old}/catalog", text)
    r = subprocess.run([BIN, "badger", "--json"], env={"HOME": b.home, "MARROW_HOME": old}, capture_output=True, text=True)
    assert len(json.loads(r.stdout)) == 1, r


def format_6(to):
    """Puts a small index of format 6 into `to`. Its two transcripts, of session 6a6a6a6a, don't exist."""
    shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)), "format-6"), to, dirs_exist_ok=True)


def an_index_of_format_6_can_be_searched(b):
    # This has to hold in every later version, whichever way that stores its own index.
    format_6(b.home), write(b.file(), said("the walrus sings"))
    assert len(b.hits("walrus")) == 2 and [h["session"] for h in b.hits("marmot")] == ["6a6a6a6a-1"]
    assert "marmot sleeps" in b.run("show", "6a6a6a6a", "1") and "marmot" in b.run("marmot", "--mine")
    assert "badger digs" in b.run("walrus", "badger", "--session", "6a6a6a6a")


def an_older_index_is_carried_over(b):
    for name in "abc":
        write(b.file(name), said(f"the walrus sings number{name}", session=name * 8))
    b.run("index"), format_6(f"{b.home}/upgrading-2"), os.makedirs(f"{b.home}/upgrading-1")
    for name in ("segments", "catalog"):
        os.rename(f"{b.home}/{name}", f"{b.home}/upgrading-1/{name}")
    os.remove(b.file("b")), os.chmod(b.file("c"), 0), write(b.file("a"), said("the heron came", session="aaaaaaaa"))
    env = {"HOME": b.home, "MARROW_HOME": b.home}
    r = subprocess.run([BIN, "walrus", "--json"], env=env, capture_output=True, text=True)
    assert "new way" in r.stderr and "of 2 transcripts" in r.stderr, r
    assert sorted(h["session"] for h in json.loads(r.stdout)) == ["6a6a6a6a-1", "bbbbbbbb", "cccccccc"], r
    assert not [n for n in os.listdir(b.home) if n.startswith(("upgrading", "old"))]
    assert not subprocess.run([BIN, "walrus"], env=env, capture_output=True, text=True).stderr
    assert len(b.hits("heron")) == 1
    os.chmod(b.file("c"), 0o600), b.run("index")
    b.run("index", "--fresh")
    assert len(b.hits("walrus")) == 3 and len(b.hits("numberc")) == 1


def a_damaged_older_index_is_kept(b):
    format_6(f"{b.home}/upgrading-1"), write(b.file(), said("the walrus sings"))
    part = f"{b.home}/upgrading-1/segments/{os.listdir(f'{b.home}/upgrading-1/segments')[0]}"
    data = bytearray(open(part, "rb").read())
    data[9] ^= 1
    open(part, "wb").write(data)
    assert len(b.hits("walrus")) == 1 and os.path.exists(f"{b.home}/old-6/catalog") and len(b.hits("walrus")) == 1


def a_mistake_in_roots_leaves_an_older_index_where_it_is(b):
    format_6(f"{b.home}/upgrading-1"), b.roots([("me", "cursor", b.src)])
    b.run("walrus", code=1)
    assert os.path.exists(f"{b.home}/upgrading-1/catalog")


def a_search_while_the_index_is_made(b):
    write(b.file(), said("the walrus sings"))
    with open(f"{b.home}/lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        assert "try again" in b.run("walrus", code=1)
    assert b.hits("walrus")


def no_transcripts_at_all_is_said(b):
    for args in (("walrus",), ("list",)):
        out = b.run(*args, code=1)
        assert os.path.dirname(b.src) in out and f"{b.home}/roots" in out, out
    write(b.file(), said("the walrus sings"))
    assert "Nothing found" in b.run("badger")


def mistakes_in_roots_stop_the_command(b):
    write(b.file(), said("the walrus sings"))
    b.roots([("me", "claude", b.src), ("me", "cursor", b.src)])
    assert "roots, line 2" in b.run("walrus", code=1)


def quotes_the_shell_took_away(b):
    write(b.file("a"), said("the disk has no space left")), write(b.file("b"), said("the disk has space, no walrus left", session="b"))
    assert len(b.hits("disk", "no space left")) == 1 and len(b.hits("disk no space left")) == 2
    assert "exactly" in b.run("disk", "no space right")


def the_year_is_shown_when_it_is_another(b):
    write(b.file(), said("the walrus sings").replace("2026-12-01", "2019-12-01"))
    assert "1 Dec 2019" in b.run("walrus") and "1 Dec 2019" in b.run("list", "--since", "2019-01-01")
    write(b.file("b"), said("the heron sings").replace(STAMP, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
    assert time.strftime(" %Y") not in b.run("heron")


def a_date_too_late_to_store(b):
    write(b.file(), said("the walrus sings").replace("2026-12-01", "2200-12-01"))
    assert "undated" in b.run("walrus")


def days_in_words(b):
    write(b.file(), said("the walrus sings").replace(STAMP, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
    assert b.hits("walrus", "--since", "yesterday") and b.hits("walrus", "--until", "today") and not b.hits("walrus", "--until", "3w")
    assert "yesterday" in b.run("walrus", "--since", "soon", code=1)


def odd_file_names_are_read_once(b):
    for name in ("a\nb", "c\td", "e\\nf"):
        write(b.file(name), said(f"the walrus sings", session=name[0] * 8))
    b.run("index")
    assert " 0 files" in b.run("index") and len(b.hits("walrus")) == 3
    assert "walrus" in b.run("raw", "aaaaaaaa", "1")


def a_name_that_is_not_text_is_reported(b):
    if sys.platform == "darwin": return  # its file systems refuse such names
    write(b.file(), said("the walrus sings"))
    write(os.fsencode(b.src) + b"/x\xff.jsonl", said("the badger sings"))
    env = {"HOME": b.home, "MARROW_HOME": b.home}
    r = subprocess.run([BIN, "walrus"], env=env, capture_output=True, text=True)
    assert "not UTF-8" in r.stderr and "walrus" in r.stdout, r


def failed_files_are_named(b):
    write(b.file(), said("the walrus sings"))
    with open(b.file("b") + ".zst", "wb") as f:
        f.write(b"\x28\xb5\x2f\xfd broken")
    env = {"HOME": b.home, "MARROW_HOME": b.home}
    r = subprocess.run([BIN, "index"], env=env, capture_output=True, text=True)
    assert "b.jsonl.zst: it is damaged" in r.stderr, r


def lines_that_are_not_there(b):
    write(b.file(), said("the walrus sings"))
    assert "has 1 lines" in b.run("show", "a", "9", code=1)
    assert "not a line number" in b.run("show", "a", "two", code=1) and "not a line number" in b.run("raw", "a", "0", code=1)
    assert "marrow list" in b.run("show", "nosuch", code=1)
    assert "at least 1" in b.run("list", "--limit", "0", code=1)


def an_empty_list_says_how_to_go_on(b):
    write(b.file(), said("the walrus sings").replace("2026-12-01", "2020-12-01"))
    assert "--since 3m" in b.run("list") and "other dates" in b.run("list", "--since", "2021-01-01")


def one_account_without_a_name(b):
    other = f"{b.home}/other/-tmp-demo"
    os.makedirs(other)
    b.roots([("", "claude", os.path.dirname(b.src)), ("work", "claude", os.path.dirname(other))])
    write(b.file(), said("the walrus sings", session="sharedid")), write(f"{other}/a.jsonl", said("the walrus dances", session="sharedid"))
    ids = sorted(r["id"] for r in b.hits("walrus"))
    assert ids == ["/sharedid", "work/sharedid"], ids
    assert "sings" in b.run("show", ids[0]) and "dances" in b.run("show", ids[1])
    assert len(b.hits("walrus", "--account", "work")) == 1
    assert "there are: work" in b.run("walrus", "--account", "", code=1)


def naming_an_account_later_keeps_its_transcripts(b):
    b.roots([("", "claude", os.path.dirname(b.src))])
    write(b.file(), said("the walrus sings")), write(b.file("b"), said("the badger sings", session="b"))
    assert "no account has a name yet" in b.run("walrus", "--account", "me", code=1)
    os.remove(b.file("b"))
    b.roots([("me", "claude", os.path.dirname(b.src))])
    assert " 0 files" in b.run("index")
    assert len(b.hits("walrus", "--account", "me")) == 1 and len(b.hits("badger", "--account", "me")) == 1


def a_second_folder_by_way_of_a_link_is_the_same(b):
    os.remove(f"{b.home}/roots")
    os.makedirs(f"{b.home}/.claude/projects/x"), os.makedirs(f"{b.home}/other"), os.makedirs(f"{b.home}/own/projects/x")
    os.symlink(f"{b.home}/.claude/projects", f"{b.home}/other/projects")
    write(f"{b.home}/.claude/projects/x/a.jsonl", said("the walrus sings")), write(f"{b.home}/own/projects/x/b.jsonl", said("the badger sings", session="b"))
    for folder, count in (("other", 1), ("own/", 2)):
        env = {"HOME": b.home, "MARROW_HOME": b.home, "CLAUDE_CONFIG_DIR": f"{b.home}/{folder}"}
        r = subprocess.run([BIN, "files"], env=env, capture_output=True, text=True)
        assert len(r.stdout.splitlines()) == count, r


def main():
    tests = [f for n, f in globals().items() if callable(f) and getattr(f, "__code__", None) and f.__code__.co_varnames[:1] == ("b",)
             and f.__code__.co_argcount == 1 and n != "main"]

    def one(f):
        with tempfile.TemporaryDirectory(prefix="marrow-test-") as d:
            try:
                f(Box(d))
                return f.__name__, ""
            except Exception as e:
                return f.__name__, f"{type(e).__name__}: {e}"[:600]

    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        results = list(pool.map(one, tests))
    for name, why in results:
        print("ok  " if not why else "FAIL", name.replace("_", " "), why)
    bad = sum(1 for _, why in results if why)
    print(f"{len(results) - bad} of {len(results)} passed")
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()
