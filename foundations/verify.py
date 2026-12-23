"""Replay the I.01–26 trial in one fresh Cargo project, or check printed values."""

import json
from pathlib import Path
import subprocess
import struct
import sys
import wave
import tempfile
import tomllib

PACKET = Path(__file__).resolve().parent
CARGO = ["cargo", "+1.88.0"]
FLAGS = ["--locked", "--offline", "--bin", "tone"]
GOALS = {"sample": "0.500000\n", "gain": "dry 0.250000\nprobe -0.031250\nwet 0.062500\n"}

COUNTS = "frames 1 counts 8192 2048\n"
CYCLE = "frame 0 0.000000\nframe 1 0.062500\nframe 2 0.000000\nframe 3 -0.062500\n"
FIFTH = "frame 4 0.000000\n"
PEAK = "peak 0.062500 at 1\n"
GOALS.update(units=COUNTS + "fits false cast -32768\nHz 880.000\n",
             shape="shaped -0.125000\n", buffer=CYCLE + FIFTH + PEAK)


OWNER = "frames 5 reset 0\ncopy 0.0625 master 0 monitor "
BORROW = "before 0.5\ncapacity unchanged true frames 2\nafter "
PLANES = "stereo [0.5, -0.25, 0.25, -0.5]\nplanes [0.5, 0.25, -0.25, -0.5]\n"
FRAME = "cue [0.125, -0.125]\nselected "
GOALS.update(owner=OWNER + "0.03125\n", borrow=BORROW + "0.25 -0.125\nempty 0\n",
             planes=PLANES + "left [0.5, 0.25] right [0.0, 0.0]\n"
             "odd false retained [0.5, 0.25, 0.0, 0.0]\n",
             frame=FRAME + "[0.25, -0.5]\n")


CYCLE4 = "[0.0, 0.125, 0.25, 0.375]"
FULL = f"full ends 0\nfull {CYCLE4}\n"
ON = "on 69 0.125\n"
NOTE = ON + "other -0.25\noff 0\n"
READ = "frames 960 peak 2048\n"


def envelope_trace(samples):
    return f"frames 4 split {samples}\nlength 4 4\nwhole {samples}\n"


GOALS.update(phase=f"split {CYCLE4} ends 0\n" + FULL, note=NOTE + "idle 0\n",
             recover=READ + "saved false\n",
             envelope=envelope_trace("[0.125, -0.125, -0.125, 0.125]"))


METER = ("symmetric (0.5, 0.5)\nasymmetric (0.5, 0.3952847)\n"
         "centered [0.125, -0.125]\nframes 2 mix ")
POLE = "[0.125, 0.09375, 0.0703125]"
STAGE = f"gain [0.5, 0.0, 0.0]\nsilent 0\nsplit {POLE} whole {POLE}\ncleared "
TAIL = " continued 0.052734375\n"
LEVELS = "levels [0.5, 0.25, 0.125]\nover "
GOALS.update(meter="visits 2\n" + METER + "[0.0, 0.0]\n",
             stage=STAGE + "0" + TAIL, runner=f"out {POLE} state 0.0703125\n",
             port=LEVELS + "[true, false, false]\n")


KNOB = "wet 0.375 -0.1875\n"
FIXED = "fixed 0.0625\n"
GOALS.update(delay="pulse [0.0, 0.0, 0.5, 0.0]\nwire -0.25\n",
             rack=FIXED + "first 0.125\nreversed 0.0625\n",
             shared="held false 0.5 []\nretry true 0.75 [0.75]\n" + KNOB)


def measurements(directory, shifted=False):
    def read(name):
        with wave.open(str(directory / name), "rb") as stream:
            require((stream.getnchannels(), stream.getsampwidth(), stream.getframerate())
                    == (1, 2, 48000), name)
            frames = stream.getnframes()
            require(frames in (480, 960), name)
            return struct.unpack(f"<{frames}h", stream.readframes(frames))

    raw = read("tone.wav")
    peak = raw[0 if shifted else 1]
    cycle = (peak, 0, -peak, 0) if shifted else (0, peak, 0, -peak)
    require(peak in (2048, 4096) and raw == cycle * (len(raw) // 4), "raw PCM")
    require(read("gate.wav") == (0, *raw[1:-1], 0), "gated PCM")
    return len(raw), peak


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def borrow_check(source, failure=None):
    # Exercise the learner's call site too. A correct helper can be applied to
    # a clone and its result swapped into the caller after it returns.
    for marker, probe in [
        ("let view = &audio;", "let original = audio.as_ptr();"),
        ('println!("after {} {}", audio[0], audio[1]);',
         'assert_eq!(original, audio.as_ptr(), "caller storage changed");'
         'assert_eq!(audio, [0.25, -0.125]);'),
    ]:
        require(source.count(marker) == 1, "Keep the supplied view and after print in main.")
        source = source.replace(marker, probe + "\n    " + marker)
    source += "\n#[test]\nfn caller_storage() { main(); }\n"
    source += (PACKET / "answers/check_borrow.rs").read_text()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "borrow.rs"
        path.write_text(source)
        exe = path.with_suffix("")
        for flags in ([], ["-O"]):
            subprocess.run(["rustc", "+1.88.0", "--edition=2024", "--test", *flags,
                            path, "-o", exe], check=True)
            run = subprocess.run([exe, "--show-output"], capture_output=True, text=True)
            report = run.stdout + run.stderr
            if failure:
                require(run.returncode == 101 and f"test {failure} ... FAILED" in report, report)
            else:
                require(run.returncode == 0 and "2 passed; 0 failed" in report, report)
                require(GOALS["borrow"] in report, "Output differs. Revisit your prediction.")


def replay(project):
    def cargo(*args, expected=0, failure=None):
        result = subprocess.run(CARGO + list(args), cwd=project, text=True, capture_output=True)
        require(result.returncode == expected, f"{args}\n{result.stdout}{result.stderr}")
        if failure:
            require(failure in result.stderr, result.stderr)
        return result.stdout

    main = project / "src/main.rs"
    cargo("generate-lockfile", "--offline")
    manifest = tomllib.loads((project / "Cargo.toml").read_text())
    require(manifest["package"]["edition"] == "2024", "edition")
    lock = (project / "Cargo.lock").read_bytes()
    require(tomllib.loads(lock.decode())["package"] == [{"name": "tone", "version": "0.1.0"}],
            "expected tone alone")
    cargo("check", *FLAGS)
    cargo("build", *FLAGS)
    cargo("test", *FLAGS)
    require(cargo("run", *FLAGS) == "Hello, world!\n", "I.02 greeting")
    print("I.01–02 fresh package, lock and greeting passed")

    def listing(path, anchor):
        source = (PACKET / path).read_text()
        begin, end = f"// ANCHOR: {anchor}", f"// ANCHOR_END: {anchor}"
        require(source.startswith(begin + "\n") and source.endswith(end + "\n")
                and source.count(begin) == source.count(end) == 1, path)
        return source

    def observe(source, expected, trace=None, shifted=False):
        main.write_text(source)
        cargo("fmt", "--all", "--", "--check")
        cargo("check", "--all-targets", "--offline", "--locked")
        cargo("clippy", "--all-targets", "--offline", "--locked", "--", "-D", "warnings")
        cargo("test", *FLAGS)
        for profile in ([], ["--release"]):
            if trace:
                require(not list((project / "out").iterdir()), "stale output")
            output = cargo("run", *FLAGS, *profile)
            if trace:
                require(measurements(project / "out", shifted) == trace, "unexpected WAV")
                for name in ("tone.wav", "gate.wav"):
                    (project / "out" / name).unlink()
            require(output == expected, f"expected {expected!r}, got {output!r}")
        return output

    def task(name, start, initial, wrong, mistaken):
        solution = listing(f"answers/{name}.rs", name)
        goal = GOALS[name]
        require(observe(start, initial) != goal, "starter met goal")
        require(observe(wrong, mistaken) != goal, "wrong edit met goal")
        require(observe(solution, goal) == goal, "solution missed goal")
        print(f"{name} starter, wrong edit and answer distinguished in debug and release")

    sample = listing("sample.rs", "sample")
    task("sample", sample, "0.250000\n", sample.replace("0.25_f32", "0.125_f32"), "0.125000\n")

    broken = listing("immutable.rs", "gain")
    main.write_text(broken)
    diagnostics = cargo("check", *FLAGS, "--message-format=json", expected=101)
    messages = [json.loads(line) for line in diagnostics.splitlines()]
    errors = [r["message"] for r in messages if r["reason"] == "compiler-message"
              and r["message"]["level"] == "error"]
    require(len(errors) == 1 and errors[0]["code"]["code"] == "E0384", diagnostics)
    spans = [(s["file_name"], s["is_primary"], s["line_start"], s["line_end"],
              s["column_start"], s["column_end"]) for s in errors[0]["spans"]]
    require(spans == [("src/main.rs", False, 8, 8, 9, 13),
                      ("src/main.rs", True, 10, 10, 5, 15)], diagnostics)
    fixed = listing("gain.rs", "gain")
    require(fixed == broken.replace("let gain = 1.", "let mut gain = 1."), "repair drift")
    main.write_text(fixed)
    cargo("check", *FLAGS, "--message-format=json")
    print("I.04 E0384 at 10:5, binding at 8:9, minimal repair passed")
    task("gain", fixed, "dry 0.250000\nprobe -0.125000\nwet 0.125000\n",
         fixed.replace("gain = 0.5;", "gain = 0.25;"),
         "dry 0.250000\nprobe -0.062500\nwet 0.062500\n")
    units = listing("units.rs", "units")
    task("units", units, COUNTS + "fits true cast 32767\nHz 440.000\n",
         units.replace("32_767", "32_768"), COUNTS + "fits false cast -32768\nHz 440.000\n")

    broken = listing("semicolon.rs", "shape")
    shape = listing("shape.rs", "shape")
    require(broken == shape.replace("x * x * x\n", "x * x * x;\n"), "E0308 repair drift")
    main.write_text(broken)
    diagnostics = cargo("check", *FLAGS, "--message-format=json", expected=101)
    messages = [json.loads(line) for line in diagnostics.splitlines()]
    errors = [r["message"] for r in messages if r["reason"] == "compiler-message"
              and r["message"]["level"] == "error"]
    require(len(errors) == 1 and (errors[0]["code"] or {}).get("code") == "E0308", diagnostics)
    spans = [(s["file_name"], s["line_start"], s["line_end"], s["column_start"], s["column_end"])
             for s in errors[0]["spans"] if s["is_primary"]]
    require(spans == [("src/main.rs", 2, 2, 21, 24)], diagnostics)
    main.write_text(shape)
    cargo("check", *FLAGS, "--message-format=json")
    task("shape", shape, "shaped 0.125000\n", shape.replace("shape(0.5)", "shape(0.0)"),
         "shaped 0.000000\n")

    writer = PACKET.parent / "pilot/guide/writer.rs"
    (project / "src/writer.rs").write_bytes(writer.read_bytes())
    render = listing("render.rs", "render")
    main.write_text(render)
    cargo("run", *FLAGS, expected=101, failure="create fresh output file: Os { code: 2,")
    require(not (project / "out").exists(), "missing-directory control")
    (project / "out").mkdir()
    for source, trace in [
        (render, (480, 4096)),
        (render.replace("480_u32", "960_u32"), (960, 4096)),
        (listing("answers/render.rs", "render"), (960, 2048)),
    ]:
        observe(source, "", trace)
    # Challenge the first gate at a phase where the raw first sample is nonzero.
    solution = listing("answers/render.rs", "render")
    shifted = solution.replace("(i % 4)", "((i + 1) % 4)")
    require(shifted != solution, "phase control drift")
    observe(shifted, "", (960, 2048), shifted=True)
    print("I.07 missing directory, raw and gated PCM and wrong gain passed")

    past = listing("past_end.rs", "buffer")
    buffer = listing("buffer.rs", "buffer")
    require(past == buffer.replace("i == audio.len()", "i > audio.len()"), "index repair drift")
    main.write_text(past)
    cargo("run", *FLAGS, expected=101,
          failure="index out of bounds: the len is 4 but the index is 4")
    task("buffer", buffer, CYCLE + PEAK, buffer.replace("4_usize", "5_usize").replace(
        "> peak.0", ">= peak.0"), CYCLE + FIFTH + "peak 0.062500 at 3\n")
    # A signed maximum and the absolute peak disagree on this second stimulus.
    solution = listing("answers/buffer.rs", "buffer")
    observe(solution.replace("-0.0625]", "-0.125]"),
            CYCLE.replace("-0.062500", "-0.125000") + FIFTH + "peak 0.125000 at 3\n")

    def repair(error, name, code, spans, old, new):
        broken = listing(f"{error}.rs", name)
        fixed = listing(f"{name}.rs", name)
        require(broken.count(old) == 1 and broken.replace(old, new) == fixed, "repair drift")
        main.write_text(broken)
        diagnostics = cargo("check", *FLAGS, "--message-format=json", expected=101)
        messages = [json.loads(line) for line in diagnostics.splitlines()]
        errors = [r["message"] for r in messages if r["reason"] == "compiler-message"
                  and r["message"]["level"] == "error"]
        require(len(errors) == 1 and (errors[0]["code"] or {}).get("code") == code, diagnostics)
        actual = [(s["file_name"], s["is_primary"], s["line_start"], s["line_end"],
                   s["column_start"], s["column_end"]) for s in errors[0]["spans"]]
        require(actual == [("src/main.rs", primary, line, line, start, end)
                           for primary, line, start, end in spans], diagnostics)
        main.write_text(fixed)
        cargo("check", *FLAGS, "--message-format=json")
        print(f"{name} {code} and repair passed")
        return fixed

    def challenge(name):
        # Supplied instructor tests run after the normal solution, in the same project.
        source = listing(f"answers/{name}.rs", name)
        extra = (PACKET / f"answers/check_{name}.rs").read_text()
        main.write_text(source + "\n" + extra)
        cargo("fmt", "--all", "--", "--check")
        cargo("clippy", "--all-targets", "--offline", "--locked", "--", "-D", "warnings")
        for profile in ([], ["--release"]):
            require("1 passed; 0 failed" in cargo("test", *FLAGS, *profile), "missing challenge")
            if name == "recover":
                # Inspect a fresh copy independently before clearing this disposable test output.
                copy = project / "out/copy.wav"
                with wave.open(str(copy), "rb") as wav:
                    require((wav.getnchannels(), wav.getframerate(), wav.getsampwidth(),
                             wav.getnframes()) == (1, 48000, 2, 3), "fresh copy format")
                    require(wav.readframes(3) == struct.pack("<3h", -32768, 0, 32767), "copy PCM")
                require(copy.stat().st_size == 50, "copy length")
                copy.unlink()
        main.write_text(source)

    owner = repair("moved", "owner", "E0382",
                   [(False, 5, 18, 23), (True, 6, 18, 23), (False, 3, 9, 18)],
                   "frames = audio.len()", "frames = master.len()")
    task("owner", owner, OWNER + "0.015625\n", owner.replace("* 0.25", "* -0.5"),
         OWNER + "-0.03125\n")

    view = '    println!("before {}", view[0]);\n'
    edit = "    let edit = &mut audio;\n"
    borrow = repair("overlap", "borrow", "E0502",
                    [(True, 15, 16, 26), (False, 14, 16, 22), (False, 16, 27, 31)],
                    edit + view, view + edit)
    task("borrow", borrow, BORROW + "0.125 -0.0625\nempty 0\n",
         borrow.replace("apply(edit, 0.25)", "apply(&mut edit.clone(), 0.5)"),
         BORROW + "0.5 -0.25\nempty 0\n")
    challenge("borrow")
    half = listing("answers/borrow.rs", "borrow")
    borrow_check(half)
    borrow_check(borrow, "caller_storage")
    borrow_check(borrow.replace("apply(edit, 0.25)", "apply(&mut edit.clone(), 0.5)"),
                 "caller_storage")
    for replacement, failure in [
        (half.replace("let mut i = 0;", "*audio = audio.clone(); let mut i = 0;"),
         "original_storage"),
        (half.replace("let after = apply(edit, 0.5);",
                      "let mut copy = edit.clone(); let after = apply(&mut copy, 0.5); *edit = copy;"),
         "caller_storage"),
    ]:
        # Both wrong edits produce the expected text. Require a storage failure.
        borrow_check(replacement, failure)
    print("I.10 clone replacements rejected in caller and helper")

    planes = listing("planes.rs", "planes")
    task("planes", planes,
         PLANES + "left [0.0, 0.0] right [-0.25, -0.5]\nodd false retained [0.0, 0.0, -0.25, -0.5]\n",
         planes.replace("left.fill(0.0)", "right[0] = 0.0"),
         PLANES + "left [0.5, 0.25] right [0.0, -0.5]\nodd false retained [0.5, 0.25, 0.0, -0.5]\n")
    challenge("planes")

    frame = repair("dangling", "frame", "E0515", [(True, 4, 5, 17), (False, 4, 6, 13)],
                   "let scratch = [block[0], block[1]];\n    &scratch[..]", "&block[..2]")
    task("frame", frame, FRAME + "[0.5, -0.25]\n",
         frame.replace("first(program)", "first(&program[1..])"), FRAME + "[-0.25, 0.25]\n")
    challenge("frame")

    phase = repair("partial", "phase", "E0382", [(False, 60, 17, 30), (True, 63, 27, 32)],
                   "split.finish()", "full.finish()")
    task("phase", phase, "split [0.0, 0.125, 0.0, 0.125] ends 0.5\n" + FULL,
         phase.replace("osc.phase = 0.0;", "osc.phase = 0.25;"),
         f"split [0.0, 0.125, 0.125, 0.25] ends 0.75\nfull ends 0.25\nfull {CYCLE4}\n")
    challenge("phase")

    ramp = "        Wave::Ramp => 0.5 * phase,\n"
    square = """        Wave::Square => {
            if phase < 0.5 {
                0.25
            } else {
                -0.25
            }
        }
"""
    note = repair("incomplete", "note", "E0004", [(True, 13, 11, 15)], ramp, ramp + square)
    task("note", note, NOTE + "idle 0.125\n", note.replace("note !=", "note =="),
         ON + "other 0\noff -0.25\nidle 0\n")
    challenge("note")

    # Recreate the same I.07 outputs cleared between rendering controls.
    main.write_text(listing("answers/render.rs", "render"))
    cargo("run", *FLAGS)
    require(measurements(project / "out") == (960, 2048), "I.07 handoff")
    gate = project / "out/gate.wav"
    original = gate.read_bytes()
    (project / "src/pcm.rs").write_text(listing("pcm.rs", "pcm"))
    recover = listing("recover.rs", "recover")
    task("recover", recover, READ + "write AlreadyExists\n",
         recover.replace("pcm::save(path, samples)?;", "let _ = pcm::save(path, samples);"),
         READ + "saved true\n")
    challenge("recover")
    require(gate.read_bytes() == original, "existing output changed")
    # Use a second encoder, including coherent size fields at and beyond the limit.
    def boundary(frames):
        with wave.open(str(gate), "wb") as wav:
            wav.setparams((1, 2, 48000, frames, "NONE", "not compressed"))
            wav.writeframes(struct.pack("<2h", 1, -32768) + bytes(2 * (frames - 2)))
        return gate.read_bytes()

    accepted = boundary(48000)
    for profile in ([], ["--release"]):
        require(cargo("run", *FLAGS, *profile) == "frames 48000 peak 32768\nsaved false\n",
                "negative full scale")
        require(gate.read_bytes() == accepted, "boundary output changed")
    excessive = boundary(48001)
    gate.unlink()
    for damaged, reason in [
        (None, "NotFound"),
        (original[:-1], "UnexpectedEof"),
        (excessive, "InvalidData"),
        (original[:22] + b"\x02" + original[23:], "InvalidData"),
        (original[:40] + b"\xff" * 4 + original[44:], "InvalidData"),
        (original + b"x", "InvalidData"),
    ]:
        if damaged is not None:
            gate.write_bytes(damaged)
        for profile in ([], ["--release"]):
            require(cargo("run", *FLAGS, *profile) == f"read {reason}\n", reason)
    gate.write_bytes(original)
    print("I.15 missing, truncated, unsupported, excessive and trailing data rejected")

    envelope = repair("twice", "envelope", "E0382", [(False, 23, 18, 27), (True, 24, 22, 29)],
                      '    println!("{:?}", deliver());\n', "")
    task("envelope", envelope, envelope_trace("[0.25, -0.125, -0.25, 0.125]"),
         envelope.replace("0.5_f32", "0.25_f32"),
         envelope_trace("[0.125, -0.0625, -0.125, 0.0625]"))
    challenge("envelope")

    count = "    let count = audio.len();\n"
    mix = """    let mix: Vec<f32> = audio
        .into_iter()
        .zip(inverse)
        .map(|(a, b)| 0.5 * (a + b))
        .collect();
"""
    meter = repair("consumed", "meter", "E0382",
                   [(False, 40, 10, 21), (True, 44, 17, 22), (False, 26, 9, 14)],
                   mix + count, count + mix)
    counted = listing("answers/meter.rs", "meter")
    task("meter", meter, "visits 0\n" + METER + "[0.0, 0.0]\n",
         counted.replace("-*x", "*x"), "visits 2\n" + METER + "[-0.5, 0.25]\n")
    challenge("meter")

    gain_impl = """impl Stage for Gain {
    fn tick(&mut self, x: f32) -> f32 {
        self.0 * x
    }
}"""
    stage = repair("missing", "stage", "E0046", [(True, 9, 1, 20), (False, 3, 5, 39)],
                   "impl Stage for Gain {}", gain_impl)
    clear = listing("answers/stage.rs", "stage")
    task("stage", stage, STAGE + "0.052734375" + TAIL,
         clear.replace("self.y = 0.0;", "self.y = 0.5;"), STAGE + "0.375" + TAIL)
    challenge("stage")

    runner = repair("unbound", "runner", "E0599", [(True, 28, 20, 24)],
                    "stage: &mut S, block: &mut [f32]) {",
                    "stage: &mut S, block: &mut [f32])\nwhere\n    S: Stage,\n{")
    chain = listing("answers/runner.rs", "runner")
    task("runner", runner, "out [0.25, 0.0, 0.0] state 0\n",
         chain.replace("run(first, block);\n    run(second, block);",
                       "run(second, block);\n    run(first, block);"),
         f"out {POLE} state 0.140625\n")
    challenge("runner")

    port = repair("mismatch", "port", "E0271", [(True, 40, 18, 49)],
                  "route(audio.iter(),", "route(audio,")
    task("port", port, LEVELS + "[true, true, false]\n", port.replace("x >=", "x <"),
         LEVELS + "[false, false, true]\n")
    challenge("port")

    delay = repair("length", "delay", "E0308",
                   [(True, 26, 30, 47), (False, 26, 19, 27)],
                   "Delay::<3>::new()", "Delay::<2>::new()")
    delayed = listing("answers/delay.rs", "delay")
    task("delay", delay, "pulse [0.0, 0.5, 0.0, 0.0]\nwire -0.25\n",
         delayed.replace("let y = self.cells", "let y = 0.5 * self.cells"),
         "pulse [0.0, 0.0, 0.25, 0.0]\nwire -0.25\n")
    challenge("delay")

    rack = repair("concrete", "rack", "E0308",
                  [(True, 35, 36, 47), (False, 35, 27, 35)],
                  "let clip: Box<Gain>", "let clip: Box<dyn Stage>")
    routed = listing("answers/rack.rs", "rack")
    task("rack", rack, FIXED + "first 0.25\nreversed 0.125\n",
         routed.replace("for stage in stages {", "for stage in stages.iter_mut().rev() {"),
         FIXED + "first 0.0625\nreversed 0.125\n")
    challenge("rack")

    shared = repair("moved_knob", "shared", "E0382",
                    [(False, 28, 17, 21), (True, 33, 23, 27), (False, 24, 9, 13)],
                    "let meter = knob;", "let meter = Rc::clone(&knob);")
    updated = listing("answers/shared.rs", "shared")
    task("shared", shared, "held false 0.25 []\nretry true 0.75 [0.75]\n" + KNOB,
         updated.replace("log.push(value)", "log.push(self.gain.get())"),
         "held false 0.5 []\nretry true 0.75 [0.5]\n" + KNOB)
    challenge("shared")

    require((project / "Cargo.lock").read_bytes() == lock, "lock changed")
    # I.24 changes the package graph for the first time.
    import library_check
    import harbor_check

    library_check.replay(project)
    harbor_check.replay(project)
    print("Volume I complete. All 26 lessons replayed in the same project.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run(CARGO + ["new", "--bin", "--edition", "2024", "--vcs", "none",
                                    "--offline", "tone"], cwd=temp, check=True)
            replay(Path(temp) / "tone")
    elif sys.argv[1:2] == ["borrow"]:
        require(len(sys.argv) == 3, "use verify.py borrow src/main.rs")
        borrow_check(Path(sys.argv[2]).read_text())
        print("Output and storage checks passed. Explain why the caller sees the edit.")
    elif sys.argv[1:] == ["render"]:
        require(measurements(Path("out")) == (960, 2048), "check duration and gain")
        print("Both WAV files match.")
    else:
        require(len(sys.argv) == 2 and sys.argv[1] in GOALS, "choose " + ", ".join([*GOALS, "render"]))
        require(sys.stdin.read() == GOALS[sys.argv[1]], "Output differs. Revisit your prediction.")
        print("Output matches. Explain the edit before moving on.")
