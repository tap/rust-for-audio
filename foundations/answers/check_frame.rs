#[test]
fn second_pair_aliases_program() {
    let program = [0., -0.125, -0.25, 0.5, -0.25, 0.5];
    let selected = {
        let cue = [0., 0.];
        select(&program, &cue)
    };
    assert!(std::ptr::eq(selected, &program[2..4]));
}
