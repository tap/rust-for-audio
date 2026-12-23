//! The grouped mono subset. Byte spans are half-open.
use std::ops::Range;

// ANCHOR: tree
#[derive(Debug, Clone, PartialEq)]
pub struct Node {
    pub span: Range<usize>,
    pub kind: Kind,
}
#[derive(Debug, Clone, PartialEq)]
pub enum Kind {
    Gain(i8),
    Delay(i8),
    Then(Box<Node>, Box<Node>),
}
impl Node {
    pub fn text(&self) -> String {
        match &self.kind {
            Kind::Gain(q) => format!("gain({q})"),
            Kind::Delay(n) => format!("delay({n})"),
            Kind::Then(a, b) => format!("({}|{})", a.text(), b.text()),
        }
    }
}
// ANCHOR_END: tree

// ANCHOR: tokens
#[derive(Debug, PartialEq)]
pub struct Fault(pub usize, pub &'static str);

struct Parser<'a> {
    text: &'a str,
    at: usize,
    count: usize,
}
impl Parser<'_> {
    fn take(&mut self, spelling: &str) -> bool {
        if self.text[self.at..].starts_with(spelling) {
            self.at += spelling.len();
            return true;
        }
        false
    }
    fn need(&mut self, spelling: &'static str) -> Result<(), Fault> {
        if self.take(spelling) {
            Ok(())
        } else {
            Err(Fault(self.at, spelling))
        }
    }
    fn integer(&mut self, signed: bool) -> Result<i8, Fault> {
        let minus = signed && self.take("-");
        let Some(&c @ b'0'..=b'9') = self.text.as_bytes().get(self.at) else {
            return Err(Fault(self.at, "digit"));
        };
        if minus && c == b'0' {
            return Err(Fault(self.at, "negative zero"));
        }
        self.at += 1;
        let n = (c - b'0') as i8;
        Ok(if minus { -n } else { n })
    }
    // ANCHOR_END: tokens

    // ANCHOR: recursion
    fn stage(&mut self, depth: usize) -> Result<Node, Fault> {
        let start = self.at;
        if depth > 8 {
            return Err(Fault(start, "depth"));
        }
        if self.count == 31 {
            return Err(Fault(start, "node count"));
        }
        self.count += 1;
        let kind = if self.take("(") {
            let a = self.stage(depth + 1)?;
            self.need("|")?;
            let b = self.stage(depth + 1)?;
            Kind::Then(Box::new(a), Box::new(b))
        } else if self.take("gain(") {
            Kind::Gain(self.integer(true)?)
        } else if self.take("delay(") {
            Kind::Delay(self.integer(false)?)
        } else {
            return Err(Fault(start, "stage"));
        };
        self.need(")")?;
        Ok(Node {
            span: start..self.at,
            kind,
        })
    }
}
pub fn parse(text: &str) -> Result<Node, Fault> {
    if text.len() > 1024 {
        return Err(Fault(1024, "bytes"));
    }
    if let Some(at) = text.bytes().position(|c| !c.is_ascii_graphic()) {
        return Err(Fault(at, "graphic ASCII"));
    }
    let mut p = Parser {
        text,
        at: 0,
        count: 0,
    };
    let tree = p.stage(1)?;
    if p.at != text.len() {
        return Err(Fault(p.at, "trailing input"));
    }
    Ok(tree)
}
// ANCHOR_END: recursion

// ANCHOR: check
#[derive(Debug)]
pub struct Checked(Node);
impl Checked {
    pub fn tree(&self) -> &Node {
        &self.0
    }
    pub fn read(text: &str) -> Result<Self, Fault> {
        fn check(n: &Node) -> Result<(), Fault> {
            match &n.kind {
                Kind::Gain(-8..=8) | Kind::Delay(1..=8) => Ok(()),
                Kind::Then(a, b) => {
                    check(a)?;
                    check(b)
                }
                _ => Err(Fault(n.span.start, "parameter range")),
            }
        }
        let root = parse(text)?;
        check(&root)?;
        Ok(Self(root))
    }
}
// ANCHOR_END: check
