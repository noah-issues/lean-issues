//! Regression tests for nested inductive non-prefixed constructor shadowing
//! (`replace_pfx` + `mk_ctors_env_ext` + `reduce_proj_core` soundness bug).
//!
//! Copy into `nanoda_lib/tests/` and run:
//!   cargo +stable test --test nested_ctor_shadow_false
//!
//! Expected results:
//!   - rejects_nested_nonprefixed_ctor_shadow_false: FAILS before fix.patch, PASSES after
//!   - accepts_valid_prefixed_nested_inductive:      PASSES before & after fix.patch
//!   - accepts_valid_nonprefixed_nested_inductive:   PASSES before & after fix.patch (no compat regression)

use std::io::Write;
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicUsize, Ordering};

static COUNTER: AtomicUsize = AtomicUsize::new(0);

const STRICT_CONFIG: &str = r#"{
  "use_stdin": true,
  "nat_extension": false,
  "string_extension": false,
  "permitted_axioms": [],
  "unpermitted_axiom_hard_error": true,
  "unsafe_permit_all_axioms": false,
  "num_threads": 2,
  "stack_size_bytes": 268435456
}"#;

const BAD_SHADOW_FALSE_NDJSON: &str = r###"{"meta":{"exporter":{"name":"lean4export","version":"3.1.0"},"format":{"version":"3.1.0"},"lean":{"githash":"0","version":"4.38.0"}}}
{"il":1,"succ":0}
{"in":1,"str":{"pre":0,"str":"u"}}
{"il":2,"param":1}
{"in":2,"str":{"pre":0,"str":"u_1"}}
{"il":3,"param":2}
{"il":4,"succ":2}
{"ie":0,"sort":0}
{"ie":1,"sort":1}
{"ie":2,"sort":2}
{"ie":3,"sort":3}
{"ie":4,"sort":4}
{"in":3,"str":{"pre":0,"str":"x"}}
{"in":4,"str":{"pre":0,"str":"False"}}
{"in":5,"str":{"pre":4,"str":"rec"}}
{"ie":5,"const":{"name":4,"us":[]}}
{"ie":6,"forallE":{"name":3,"type":5,"body":2,"binderInfo":"default"}}
{"ie":7,"bvar":1}
{"ie":8,"bvar":0}
{"ie":9,"app":{"fn":7,"arg":8}}
{"ie":10,"forallE":{"name":3,"type":5,"body":9,"binderInfo":"default"}}
{"ie":11,"forallE":{"name":3,"type":6,"body":10,"binderInfo":"default"}}
{"inductive":{"types":[{"name":4,"levelParams":[],"type":0,"numParams":0,"numIndices":0,"all":[4],"ctors":[],"numNested":0,"isRec":false,"isUnsafe":false,"isReflexive":false}],"ctors":[],"recs":[{"name":5,"levelParams":[1],"type":11,"all":[4],"numParams":0,"numIndices":0,"numMotives":1,"numMinors":0,"k":false,"isUnsafe":false,"rules":[]}]}}
{"in":6,"str":{"pre":0,"str":"Cov"}}
{"in":7,"str":{"pre":0,"str":"Mk"}}
{"in":8,"str":{"pre":6,"str":"rec"}}
{"ie":12,"const":{"name":6,"us":[2]}}
{"ie":13,"const":{"name":6,"us":[0]}}
{"ie":14,"const":{"name":7,"us":[2]}}
{"ie":15,"const":{"name":7,"us":[0]}}
{"ie":16,"forallE":{"name":3,"type":1,"body":4,"binderInfo":"default"}}
{"ie":17,"forallE":{"name":3,"type":2,"body":16,"binderInfo":"default"}}
{"ie":18,"bvar":2}
{"ie":19,"app":{"fn":12,"arg":18}}
{"ie":20,"app":{"fn":19,"arg":7}}
{"ie":21,"forallE":{"name":3,"type":2,"body":20,"binderInfo":"default"}}
{"ie":22,"forallE":{"name":3,"type":1,"body":21,"binderInfo":"default"}}
{"ie":23,"forallE":{"name":3,"type":2,"body":22,"binderInfo":"default"}}
{"ie":24,"app":{"fn":12,"arg":7}}
{"ie":25,"app":{"fn":24,"arg":8}}
{"ie":26,"forallE":{"name":3,"type":25,"body":3,"binderInfo":"default"}}
{"ie":27,"bvar":3}
{"ie":28,"app":{"fn":14,"arg":27}}
{"ie":29,"app":{"fn":28,"arg":18}}
{"ie":30,"app":{"fn":29,"arg":8}}
{"ie":31,"app":{"fn":7,"arg":30}}
{"ie":32,"forallE":{"name":3,"type":2,"body":31,"binderInfo":"default"}}
{"ie":33,"app":{"fn":12,"arg":27}}
{"ie":34,"app":{"fn":33,"arg":18}}
{"ie":35,"app":{"fn":18,"arg":8}}
{"ie":36,"forallE":{"name":3,"type":34,"body":35,"binderInfo":"default"}}
{"ie":37,"forallE":{"name":3,"type":32,"body":36,"binderInfo":"default"}}
{"ie":38,"forallE":{"name":3,"type":26,"body":37,"binderInfo":"default"}}
{"ie":39,"forallE":{"name":3,"type":1,"body":38,"binderInfo":"default"}}
{"ie":40,"forallE":{"name":3,"type":2,"body":39,"binderInfo":"default"}}
{"ie":41,"lam":{"name":3,"type":2,"body":9,"binderInfo":"default"}}
{"ie":42,"lam":{"name":3,"type":32,"body":41,"binderInfo":"default"}}
{"ie":43,"lam":{"name":3,"type":26,"body":42,"binderInfo":"default"}}
{"ie":44,"lam":{"name":3,"type":1,"body":43,"binderInfo":"default"}}
{"ie":45,"lam":{"name":3,"type":2,"body":44,"binderInfo":"default"}}
{"inductive":{"types":[{"name":6,"levelParams":[1],"type":17,"numParams":2,"numIndices":0,"all":[6],"ctors":[7],"numNested":0,"isRec":false,"isUnsafe":false,"isReflexive":false}],"ctors":[{"name":7,"levelParams":[1],"type":23,"induct":6,"cidx":0,"numParams":2,"numFields":1,"isUnsafe":false}],"recs":[{"name":8,"levelParams":[2,1],"type":40,"all":[6],"numParams":2,"numIndices":0,"numMotives":1,"numMinors":1,"k":false,"isUnsafe":false,"rules":[{"ctor":7,"nfields":1,"rhs":45}]}]}}
{"in":9,"str":{"pre":0,"str":"Shadow"}}
{"in":10,"str":{"pre":9,"str":"step"}}
{"in":11,"str":{"pre":9,"str":"rec"}}
{"in":12,"str":{"pre":9,"str":"rec_1"}}
{"ie":46,"const":{"name":9,"us":[]}}
{"ie":47,"const":{"name":10,"us":[]}}
{"ie":48,"app":{"fn":13,"arg":5}}
{"ie":49,"app":{"fn":48,"arg":46}}
{"ie":50,"const":{"name":12,"us":[2]}}
{"ie":51,"forallE":{"name":3,"type":46,"body":2,"binderInfo":"default"}}
{"ie":52,"forallE":{"name":3,"type":49,"body":2,"binderInfo":"default"}}
{"ie":53,"app":{"fn":47,"arg":7}}
{"ie":54,"app":{"fn":27,"arg":53}}
{"ie":55,"bvar":4}
{"ie":56,"app":{"fn":47,"arg":18}}
{"ie":57,"app":{"fn":55,"arg":56}}
{"ie":58,"forallE":{"name":3,"type":5,"body":57,"binderInfo":"default"}}
{"ie":59,"app":{"fn":14,"arg":54}}
{"ie":60,"app":{"fn":59,"arg":46}}
{"ie":61,"app":{"fn":60,"arg":58}}
{"ie":62,"proj":{"typeName":6,"idx":0,"struct":61}}
{"ie":63,"forallE":{"name":3,"type":9,"body":62,"binderInfo":"default"}}
{"ie":64,"forallE":{"name":3,"type":49,"body":63,"binderInfo":"default"}}
{"ie":65,"app":{"fn":15,"arg":5}}
{"ie":66,"app":{"fn":65,"arg":46}}
{"ie":67,"app":{"fn":66,"arg":8}}
{"ie":68,"app":{"fn":18,"arg":67}}
{"ie":69,"forallE":{"name":3,"type":0,"body":68,"binderInfo":"default"}}
{"ie":70,"app":{"fn":55,"arg":8}}
{"ie":71,"forallE":{"name":3,"type":46,"body":70,"binderInfo":"default"}}
{"ie":72,"forallE":{"name":3,"type":69,"body":71,"binderInfo":"default"}}
{"ie":73,"forallE":{"name":3,"type":64,"body":72,"binderInfo":"default"}}
{"ie":74,"forallE":{"name":3,"type":52,"body":73,"binderInfo":"default"}}
{"ie":75,"forallE":{"name":3,"type":51,"body":74,"binderInfo":"default"}}
{"ie":76,"app":{"fn":27,"arg":8}}
{"ie":77,"forallE":{"name":3,"type":49,"body":76,"binderInfo":"default"}}
{"ie":78,"forallE":{"name":3,"type":69,"body":77,"binderInfo":"default"}}
{"ie":79,"forallE":{"name":3,"type":64,"body":78,"binderInfo":"default"}}
{"ie":80,"forallE":{"name":3,"type":52,"body":79,"binderInfo":"default"}}
{"ie":81,"forallE":{"name":3,"type":51,"body":80,"binderInfo":"default"}}
{"ie":82,"app":{"fn":50,"arg":55}}
{"ie":83,"app":{"fn":82,"arg":27}}
{"ie":84,"app":{"fn":83,"arg":18}}
{"ie":85,"app":{"fn":84,"arg":7}}
{"ie":86,"app":{"fn":85,"arg":8}}
{"ie":87,"app":{"fn":35,"arg":86}}
{"ie":88,"lam":{"name":3,"type":49,"body":87,"binderInfo":"default"}}
{"ie":89,"lam":{"name":3,"type":69,"body":88,"binderInfo":"default"}}
{"ie":90,"lam":{"name":3,"type":64,"body":89,"binderInfo":"default"}}
{"ie":91,"lam":{"name":3,"type":52,"body":90,"binderInfo":"default"}}
{"ie":92,"lam":{"name":3,"type":51,"body":91,"binderInfo":"default"}}
{"ie":93,"lam":{"name":3,"type":0,"body":9,"binderInfo":"default"}}
{"ie":94,"lam":{"name":3,"type":69,"body":93,"binderInfo":"default"}}
{"ie":95,"lam":{"name":3,"type":64,"body":94,"binderInfo":"default"}}
{"ie":96,"lam":{"name":3,"type":52,"body":95,"binderInfo":"default"}}
{"ie":97,"lam":{"name":3,"type":51,"body":96,"binderInfo":"default"}}
{"ie":98,"forallE":{"name":3,"type":49,"body":46,"binderInfo":"default"}}
{"inductive":{"types":[{"name":9,"levelParams":[],"type":1,"numParams":0,"numIndices":0,"all":[9],"ctors":[10],"numNested":1,"isRec":true,"isUnsafe":false,"isReflexive":false}],"ctors":[{"name":10,"levelParams":[],"type":98,"induct":9,"cidx":0,"numParams":0,"numFields":1,"isUnsafe":false}],"recs":[{"name":11,"levelParams":[1],"type":75,"all":[9],"numParams":0,"numIndices":0,"numMotives":2,"numMinors":2,"k":false,"isUnsafe":false,"rules":[{"ctor":10,"nfields":1,"rhs":92}]},{"name":12,"levelParams":[1],"type":81,"all":[9],"numParams":0,"numIndices":0,"numMotives":2,"numMinors":2,"k":false,"isUnsafe":false,"rules":[{"ctor":7,"nfields":1,"rhs":97}]}]}}
{"ie":99,"lam":{"name":3,"type":5,"body":8,"binderInfo":"default"}}
{"ie":100,"forallE":{"name":3,"type":5,"body":5,"binderInfo":"default"}}
{"ie":101,"app":{"fn":66,"arg":5}}
{"ie":102,"app":{"fn":47,"arg":101}}
{"in":13,"str":{"pre":0,"str":"boom"}}
{"ie":103,"const":{"name":11,"us":[0]}}
{"ie":104,"lam":{"name":3,"type":46,"body":5,"binderInfo":"default"}}
{"ie":105,"lam":{"name":3,"type":49,"body":100,"binderInfo":"default"}}
{"ie":106,"lam":{"name":3,"type":100,"body":99,"binderInfo":"default"}}
{"ie":107,"lam":{"name":3,"type":49,"body":106,"binderInfo":"default"}}
{"ie":108,"lam":{"name":3,"type":0,"body":99,"binderInfo":"default"}}
{"ie":109,"app":{"fn":103,"arg":104}}
{"ie":110,"app":{"fn":109,"arg":105}}
{"ie":111,"app":{"fn":110,"arg":107}}
{"ie":112,"app":{"fn":111,"arg":108}}
{"ie":113,"app":{"fn":112,"arg":102}}
{"thm":{"name":13,"levelParams":[],"type":5,"value":113,"all":[13]}}
"###;

const VALID_PREFIXED_NESTED_NDJSON: &str = r###"{"meta":{"exporter":{"name":"lean4export","version":"3.1.0"},"format":{"version":"3.1.0"},"lean":{"githash":"0","version":"4.38.0"}}}
{"il":1,"succ":0}
{"in":1,"str":{"pre":0,"str":"u"}}
{"il":2,"param":1}
{"in":2,"str":{"pre":0,"str":"u_1"}}
{"il":3,"param":2}
{"il":4,"succ":2}
{"ie":0,"sort":0}
{"ie":1,"sort":1}
{"ie":2,"sort":2}
{"ie":3,"sort":3}
{"ie":4,"sort":4}
{"in":3,"str":{"pre":0,"str":"x"}}
{"in":4,"str":{"pre":0,"str":"False"}}
{"in":5,"str":{"pre":4,"str":"rec"}}
{"ie":5,"const":{"name":4,"us":[]}}
{"ie":6,"forallE":{"name":3,"type":5,"body":2,"binderInfo":"default"}}
{"ie":7,"bvar":1}
{"ie":8,"bvar":0}
{"ie":9,"app":{"fn":7,"arg":8}}
{"ie":10,"forallE":{"name":3,"type":5,"body":9,"binderInfo":"default"}}
{"ie":11,"forallE":{"name":3,"type":6,"body":10,"binderInfo":"default"}}
{"inductive":{"types":[{"name":4,"levelParams":[],"type":0,"numParams":0,"numIndices":0,"all":[4],"ctors":[],"numNested":0,"isRec":false,"isUnsafe":false,"isReflexive":false}],"ctors":[],"recs":[{"name":5,"levelParams":[1],"type":11,"all":[4],"numParams":0,"numIndices":0,"numMotives":1,"numMinors":0,"k":false,"isUnsafe":false,"rules":[]}]}}
{"in":6,"str":{"pre":0,"str":"Cov"}}
{"in":7,"str":{"pre":6,"str":"Mk"}}
{"in":8,"str":{"pre":6,"str":"rec"}}
{"ie":12,"const":{"name":6,"us":[2]}}
{"ie":13,"const":{"name":6,"us":[0]}}
{"ie":14,"const":{"name":7,"us":[2]}}
{"ie":15,"const":{"name":7,"us":[0]}}
{"ie":16,"forallE":{"name":3,"type":1,"body":4,"binderInfo":"default"}}
{"ie":17,"forallE":{"name":3,"type":2,"body":16,"binderInfo":"default"}}
{"ie":18,"bvar":2}
{"ie":19,"app":{"fn":12,"arg":18}}
{"ie":20,"app":{"fn":19,"arg":7}}
{"ie":21,"forallE":{"name":3,"type":2,"body":20,"binderInfo":"default"}}
{"ie":22,"forallE":{"name":3,"type":1,"body":21,"binderInfo":"default"}}
{"ie":23,"forallE":{"name":3,"type":2,"body":22,"binderInfo":"default"}}
{"ie":24,"app":{"fn":12,"arg":7}}
{"ie":25,"app":{"fn":24,"arg":8}}
{"ie":26,"forallE":{"name":3,"type":25,"body":3,"binderInfo":"default"}}
{"ie":27,"bvar":3}
{"ie":28,"app":{"fn":14,"arg":27}}
{"ie":29,"app":{"fn":28,"arg":18}}
{"ie":30,"app":{"fn":29,"arg":8}}
{"ie":31,"app":{"fn":7,"arg":30}}
{"ie":32,"forallE":{"name":3,"type":2,"body":31,"binderInfo":"default"}}
{"ie":33,"app":{"fn":12,"arg":27}}
{"ie":34,"app":{"fn":33,"arg":18}}
{"ie":35,"app":{"fn":18,"arg":8}}
{"ie":36,"forallE":{"name":3,"type":34,"body":35,"binderInfo":"default"}}
{"ie":37,"forallE":{"name":3,"type":32,"body":36,"binderInfo":"default"}}
{"ie":38,"forallE":{"name":3,"type":26,"body":37,"binderInfo":"default"}}
{"ie":39,"forallE":{"name":3,"type":1,"body":38,"binderInfo":"default"}}
{"ie":40,"forallE":{"name":3,"type":2,"body":39,"binderInfo":"default"}}
{"ie":41,"lam":{"name":3,"type":2,"body":9,"binderInfo":"default"}}
{"ie":42,"lam":{"name":3,"type":32,"body":41,"binderInfo":"default"}}
{"ie":43,"lam":{"name":3,"type":26,"body":42,"binderInfo":"default"}}
{"ie":44,"lam":{"name":3,"type":1,"body":43,"binderInfo":"default"}}
{"ie":45,"lam":{"name":3,"type":2,"body":44,"binderInfo":"default"}}
{"inductive":{"types":[{"name":6,"levelParams":[1],"type":17,"numParams":2,"numIndices":0,"all":[6],"ctors":[7],"numNested":0,"isRec":false,"isUnsafe":false,"isReflexive":false}],"ctors":[{"name":7,"levelParams":[1],"type":23,"induct":6,"cidx":0,"numParams":2,"numFields":1,"isUnsafe":false}],"recs":[{"name":8,"levelParams":[2,1],"type":40,"all":[6],"numParams":2,"numIndices":0,"numMotives":1,"numMinors":1,"k":false,"isUnsafe":false,"rules":[{"ctor":7,"nfields":1,"rhs":45}]}]}}
{"in":9,"str":{"pre":0,"str":"Shadow"}}
{"in":10,"str":{"pre":9,"str":"step"}}
{"in":11,"str":{"pre":9,"str":"rec"}}
{"in":12,"str":{"pre":9,"str":"rec_1"}}
{"ie":46,"const":{"name":9,"us":[]}}
{"ie":47,"const":{"name":10,"us":[]}}
{"ie":48,"app":{"fn":13,"arg":5}}
{"ie":49,"app":{"fn":48,"arg":46}}
{"ie":50,"const":{"name":12,"us":[2]}}
{"ie":51,"forallE":{"name":3,"type":46,"body":2,"binderInfo":"default"}}
{"ie":52,"forallE":{"name":3,"type":49,"body":2,"binderInfo":"default"}}
{"ie":53,"app":{"fn":47,"arg":7}}
{"ie":54,"app":{"fn":27,"arg":53}}
{"ie":55,"forallE":{"name":3,"type":9,"body":54,"binderInfo":"default"}}
{"ie":56,"forallE":{"name":3,"type":49,"body":55,"binderInfo":"default"}}
{"ie":57,"app":{"fn":15,"arg":5}}
{"ie":58,"app":{"fn":57,"arg":46}}
{"ie":59,"app":{"fn":58,"arg":8}}
{"ie":60,"app":{"fn":18,"arg":59}}
{"ie":61,"forallE":{"name":3,"type":0,"body":60,"binderInfo":"default"}}
{"ie":62,"bvar":4}
{"ie":63,"app":{"fn":62,"arg":8}}
{"ie":64,"forallE":{"name":3,"type":46,"body":63,"binderInfo":"default"}}
{"ie":65,"forallE":{"name":3,"type":61,"body":64,"binderInfo":"default"}}
{"ie":66,"forallE":{"name":3,"type":56,"body":65,"binderInfo":"default"}}
{"ie":67,"forallE":{"name":3,"type":52,"body":66,"binderInfo":"default"}}
{"ie":68,"forallE":{"name":3,"type":51,"body":67,"binderInfo":"default"}}
{"ie":69,"app":{"fn":27,"arg":8}}
{"ie":70,"forallE":{"name":3,"type":49,"body":69,"binderInfo":"default"}}
{"ie":71,"forallE":{"name":3,"type":61,"body":70,"binderInfo":"default"}}
{"ie":72,"forallE":{"name":3,"type":56,"body":71,"binderInfo":"default"}}
{"ie":73,"forallE":{"name":3,"type":52,"body":72,"binderInfo":"default"}}
{"ie":74,"forallE":{"name":3,"type":51,"body":73,"binderInfo":"default"}}
{"ie":75,"app":{"fn":50,"arg":62}}
{"ie":76,"app":{"fn":75,"arg":27}}
{"ie":77,"app":{"fn":76,"arg":18}}
{"ie":78,"app":{"fn":77,"arg":7}}
{"ie":79,"app":{"fn":78,"arg":8}}
{"ie":80,"app":{"fn":35,"arg":79}}
{"ie":81,"lam":{"name":3,"type":49,"body":80,"binderInfo":"default"}}
{"ie":82,"lam":{"name":3,"type":61,"body":81,"binderInfo":"default"}}
{"ie":83,"lam":{"name":3,"type":56,"body":82,"binderInfo":"default"}}
{"ie":84,"lam":{"name":3,"type":52,"body":83,"binderInfo":"default"}}
{"ie":85,"lam":{"name":3,"type":51,"body":84,"binderInfo":"default"}}
{"ie":86,"lam":{"name":3,"type":0,"body":9,"binderInfo":"default"}}
{"ie":87,"lam":{"name":3,"type":61,"body":86,"binderInfo":"default"}}
{"ie":88,"lam":{"name":3,"type":56,"body":87,"binderInfo":"default"}}
{"ie":89,"lam":{"name":3,"type":52,"body":88,"binderInfo":"default"}}
{"ie":90,"lam":{"name":3,"type":51,"body":89,"binderInfo":"default"}}
{"ie":91,"forallE":{"name":3,"type":49,"body":46,"binderInfo":"default"}}
{"inductive":{"types":[{"name":9,"levelParams":[],"type":1,"numParams":0,"numIndices":0,"all":[9],"ctors":[10],"numNested":1,"isRec":true,"isUnsafe":false,"isReflexive":false}],"ctors":[{"name":10,"levelParams":[],"type":91,"induct":9,"cidx":0,"numParams":0,"numFields":1,"isUnsafe":false}],"recs":[{"name":11,"levelParams":[1],"type":68,"all":[9],"numParams":0,"numIndices":0,"numMotives":2,"numMinors":2,"k":false,"isUnsafe":false,"rules":[{"ctor":10,"nfields":1,"rhs":85}]},{"name":12,"levelParams":[1],"type":74,"all":[9],"numParams":0,"numIndices":0,"numMotives":2,"numMinors":2,"k":false,"isUnsafe":false,"rules":[{"ctor":7,"nfields":1,"rhs":90}]}]}}
{"ie":92,"lam":{"name":3,"type":5,"body":8,"binderInfo":"default"}}
{"ie":93,"forallE":{"name":3,"type":5,"body":5,"binderInfo":"default"}}
{"ie":94,"app":{"fn":58,"arg":5}}
{"ie":95,"app":{"fn":47,"arg":94}}
{"in":13,"str":{"pre":0,"str":"ok"}}
{"ie":96,"const":{"name":11,"us":[0]}}
{"ie":97,"lam":{"name":3,"type":46,"body":93,"binderInfo":"default"}}
{"ie":98,"lam":{"name":3,"type":49,"body":93,"binderInfo":"default"}}
{"ie":99,"lam":{"name":3,"type":93,"body":8,"binderInfo":"default"}}
{"ie":100,"lam":{"name":3,"type":49,"body":99,"binderInfo":"default"}}
{"ie":101,"lam":{"name":3,"type":0,"body":92,"binderInfo":"default"}}
{"ie":102,"app":{"fn":96,"arg":97}}
{"ie":103,"app":{"fn":102,"arg":98}}
{"ie":104,"app":{"fn":103,"arg":100}}
{"ie":105,"app":{"fn":104,"arg":101}}
{"ie":106,"app":{"fn":105,"arg":95}}
{"thm":{"name":13,"levelParams":[],"type":93,"value":106,"all":[13]}}
"###;

const VALID_NONPREFIXED_NESTED_NDJSON: &str = r###"{"meta":{"exporter":{"name":"lean4export","version":"3.1.0"},"format":{"version":"3.1.0"},"lean":{"githash":"0","version":"4.38.0"}}}
{"il":1,"succ":0}
{"in":1,"str":{"pre":0,"str":"u"}}
{"il":2,"param":1}
{"in":2,"str":{"pre":0,"str":"u_1"}}
{"il":3,"param":2}
{"il":4,"succ":2}
{"ie":0,"sort":0}
{"ie":1,"sort":1}
{"ie":2,"sort":2}
{"ie":3,"sort":3}
{"ie":4,"sort":4}
{"in":3,"str":{"pre":0,"str":"x"}}
{"in":4,"str":{"pre":0,"str":"False"}}
{"in":5,"str":{"pre":4,"str":"rec"}}
{"ie":5,"const":{"name":4,"us":[]}}
{"ie":6,"forallE":{"name":3,"type":5,"body":2,"binderInfo":"default"}}
{"ie":7,"bvar":1}
{"ie":8,"bvar":0}
{"ie":9,"app":{"fn":7,"arg":8}}
{"ie":10,"forallE":{"name":3,"type":5,"body":9,"binderInfo":"default"}}
{"ie":11,"forallE":{"name":3,"type":6,"body":10,"binderInfo":"default"}}
{"inductive":{"types":[{"name":4,"levelParams":[],"type":0,"numParams":0,"numIndices":0,"all":[4],"ctors":[],"numNested":0,"isRec":false,"isUnsafe":false,"isReflexive":false}],"ctors":[],"recs":[{"name":5,"levelParams":[1],"type":11,"all":[4],"numParams":0,"numIndices":0,"numMotives":1,"numMinors":0,"k":false,"isUnsafe":false,"rules":[]}]}}
{"in":6,"str":{"pre":0,"str":"Cov"}}
{"in":7,"str":{"pre":0,"str":"Mk"}}
{"in":8,"str":{"pre":6,"str":"rec"}}
{"ie":12,"const":{"name":6,"us":[2]}}
{"ie":13,"const":{"name":6,"us":[0]}}
{"ie":14,"const":{"name":7,"us":[2]}}
{"ie":15,"const":{"name":7,"us":[0]}}
{"ie":16,"forallE":{"name":3,"type":1,"body":4,"binderInfo":"default"}}
{"ie":17,"forallE":{"name":3,"type":2,"body":16,"binderInfo":"default"}}
{"ie":18,"bvar":2}
{"ie":19,"app":{"fn":12,"arg":18}}
{"ie":20,"app":{"fn":19,"arg":7}}
{"ie":21,"forallE":{"name":3,"type":2,"body":20,"binderInfo":"default"}}
{"ie":22,"forallE":{"name":3,"type":1,"body":21,"binderInfo":"default"}}
{"ie":23,"forallE":{"name":3,"type":2,"body":22,"binderInfo":"default"}}
{"ie":24,"app":{"fn":12,"arg":7}}
{"ie":25,"app":{"fn":24,"arg":8}}
{"ie":26,"forallE":{"name":3,"type":25,"body":3,"binderInfo":"default"}}
{"ie":27,"bvar":3}
{"ie":28,"app":{"fn":14,"arg":27}}
{"ie":29,"app":{"fn":28,"arg":18}}
{"ie":30,"app":{"fn":29,"arg":8}}
{"ie":31,"app":{"fn":7,"arg":30}}
{"ie":32,"forallE":{"name":3,"type":2,"body":31,"binderInfo":"default"}}
{"ie":33,"app":{"fn":12,"arg":27}}
{"ie":34,"app":{"fn":33,"arg":18}}
{"ie":35,"app":{"fn":18,"arg":8}}
{"ie":36,"forallE":{"name":3,"type":34,"body":35,"binderInfo":"default"}}
{"ie":37,"forallE":{"name":3,"type":32,"body":36,"binderInfo":"default"}}
{"ie":38,"forallE":{"name":3,"type":26,"body":37,"binderInfo":"default"}}
{"ie":39,"forallE":{"name":3,"type":1,"body":38,"binderInfo":"default"}}
{"ie":40,"forallE":{"name":3,"type":2,"body":39,"binderInfo":"default"}}
{"ie":41,"lam":{"name":3,"type":2,"body":9,"binderInfo":"default"}}
{"ie":42,"lam":{"name":3,"type":32,"body":41,"binderInfo":"default"}}
{"ie":43,"lam":{"name":3,"type":26,"body":42,"binderInfo":"default"}}
{"ie":44,"lam":{"name":3,"type":1,"body":43,"binderInfo":"default"}}
{"ie":45,"lam":{"name":3,"type":2,"body":44,"binderInfo":"default"}}
{"inductive":{"types":[{"name":6,"levelParams":[1],"type":17,"numParams":2,"numIndices":0,"all":[6],"ctors":[7],"numNested":0,"isRec":false,"isUnsafe":false,"isReflexive":false}],"ctors":[{"name":7,"levelParams":[1],"type":23,"induct":6,"cidx":0,"numParams":2,"numFields":1,"isUnsafe":false}],"recs":[{"name":8,"levelParams":[2,1],"type":40,"all":[6],"numParams":2,"numIndices":0,"numMotives":1,"numMinors":1,"k":false,"isUnsafe":false,"rules":[{"ctor":7,"nfields":1,"rhs":45}]}]}}
{"in":9,"str":{"pre":0,"str":"Shadow"}}
{"in":10,"str":{"pre":9,"str":"step"}}
{"in":11,"str":{"pre":9,"str":"rec"}}
{"in":12,"str":{"pre":9,"str":"rec_1"}}
{"ie":46,"const":{"name":9,"us":[]}}
{"ie":47,"const":{"name":10,"us":[]}}
{"ie":48,"app":{"fn":13,"arg":5}}
{"ie":49,"app":{"fn":48,"arg":46}}
{"ie":50,"const":{"name":12,"us":[2]}}
{"ie":51,"forallE":{"name":3,"type":46,"body":2,"binderInfo":"default"}}
{"ie":52,"forallE":{"name":3,"type":49,"body":2,"binderInfo":"default"}}
{"ie":53,"app":{"fn":47,"arg":7}}
{"ie":54,"app":{"fn":27,"arg":53}}
{"ie":55,"forallE":{"name":3,"type":9,"body":54,"binderInfo":"default"}}
{"ie":56,"forallE":{"name":3,"type":49,"body":55,"binderInfo":"default"}}
{"ie":57,"app":{"fn":15,"arg":5}}
{"ie":58,"app":{"fn":57,"arg":46}}
{"ie":59,"app":{"fn":58,"arg":8}}
{"ie":60,"app":{"fn":18,"arg":59}}
{"ie":61,"forallE":{"name":3,"type":0,"body":60,"binderInfo":"default"}}
{"ie":62,"bvar":4}
{"ie":63,"app":{"fn":62,"arg":8}}
{"ie":64,"forallE":{"name":3,"type":46,"body":63,"binderInfo":"default"}}
{"ie":65,"forallE":{"name":3,"type":61,"body":64,"binderInfo":"default"}}
{"ie":66,"forallE":{"name":3,"type":56,"body":65,"binderInfo":"default"}}
{"ie":67,"forallE":{"name":3,"type":52,"body":66,"binderInfo":"default"}}
{"ie":68,"forallE":{"name":3,"type":51,"body":67,"binderInfo":"default"}}
{"ie":69,"app":{"fn":27,"arg":8}}
{"ie":70,"forallE":{"name":3,"type":49,"body":69,"binderInfo":"default"}}
{"ie":71,"forallE":{"name":3,"type":61,"body":70,"binderInfo":"default"}}
{"ie":72,"forallE":{"name":3,"type":56,"body":71,"binderInfo":"default"}}
{"ie":73,"forallE":{"name":3,"type":52,"body":72,"binderInfo":"default"}}
{"ie":74,"forallE":{"name":3,"type":51,"body":73,"binderInfo":"default"}}
{"ie":75,"app":{"fn":50,"arg":62}}
{"ie":76,"app":{"fn":75,"arg":27}}
{"ie":77,"app":{"fn":76,"arg":18}}
{"ie":78,"app":{"fn":77,"arg":7}}
{"ie":79,"app":{"fn":78,"arg":8}}
{"ie":80,"app":{"fn":35,"arg":79}}
{"ie":81,"lam":{"name":3,"type":49,"body":80,"binderInfo":"default"}}
{"ie":82,"lam":{"name":3,"type":61,"body":81,"binderInfo":"default"}}
{"ie":83,"lam":{"name":3,"type":56,"body":82,"binderInfo":"default"}}
{"ie":84,"lam":{"name":3,"type":52,"body":83,"binderInfo":"default"}}
{"ie":85,"lam":{"name":3,"type":51,"body":84,"binderInfo":"default"}}
{"ie":86,"lam":{"name":3,"type":0,"body":9,"binderInfo":"default"}}
{"ie":87,"lam":{"name":3,"type":61,"body":86,"binderInfo":"default"}}
{"ie":88,"lam":{"name":3,"type":56,"body":87,"binderInfo":"default"}}
{"ie":89,"lam":{"name":3,"type":52,"body":88,"binderInfo":"default"}}
{"ie":90,"lam":{"name":3,"type":51,"body":89,"binderInfo":"default"}}
{"ie":91,"forallE":{"name":3,"type":49,"body":46,"binderInfo":"default"}}
{"inductive":{"types":[{"name":9,"levelParams":[],"type":1,"numParams":0,"numIndices":0,"all":[9],"ctors":[10],"numNested":1,"isRec":true,"isUnsafe":false,"isReflexive":false}],"ctors":[{"name":10,"levelParams":[],"type":91,"induct":9,"cidx":0,"numParams":0,"numFields":1,"isUnsafe":false}],"recs":[{"name":11,"levelParams":[1],"type":68,"all":[9],"numParams":0,"numIndices":0,"numMotives":2,"numMinors":2,"k":false,"isUnsafe":false,"rules":[{"ctor":10,"nfields":1,"rhs":85}]},{"name":12,"levelParams":[1],"type":74,"all":[9],"numParams":0,"numIndices":0,"numMotives":2,"numMinors":2,"k":false,"isUnsafe":false,"rules":[{"ctor":7,"nfields":1,"rhs":90}]}]}}
{"ie":92,"lam":{"name":3,"type":5,"body":8,"binderInfo":"default"}}
{"ie":93,"forallE":{"name":3,"type":5,"body":5,"binderInfo":"default"}}
{"ie":94,"app":{"fn":58,"arg":5}}
{"ie":95,"app":{"fn":47,"arg":94}}
{"in":13,"str":{"pre":0,"str":"ok"}}
{"ie":96,"const":{"name":11,"us":[0]}}
{"ie":97,"lam":{"name":3,"type":46,"body":93,"binderInfo":"default"}}
{"ie":98,"lam":{"name":3,"type":49,"body":93,"binderInfo":"default"}}
{"ie":99,"lam":{"name":3,"type":93,"body":8,"binderInfo":"default"}}
{"ie":100,"lam":{"name":3,"type":49,"body":99,"binderInfo":"default"}}
{"ie":101,"lam":{"name":3,"type":0,"body":92,"binderInfo":"default"}}
{"ie":102,"app":{"fn":96,"arg":97}}
{"ie":103,"app":{"fn":102,"arg":98}}
{"ie":104,"app":{"fn":103,"arg":100}}
{"ie":105,"app":{"fn":104,"arg":101}}
{"ie":106,"app":{"fn":105,"arg":95}}
{"thm":{"name":13,"levelParams":[],"type":93,"value":106,"all":[13]}}
"###;

fn run_nanoda_strict(ndjson: &str) -> std::process::Output {
    let id = COUNTER.fetch_add(1, Ordering::Relaxed);
    let cfg_path = std::env::temp_dir().join(format!(
        "nanoda_nested_ctor_shadow_cfg_{}__{}.json",
        std::process::id(),
        id
    ));
    std::fs::write(&cfg_path, STRICT_CONFIG).expect("write temp nanoda config");

    let mut child = Command::new(env!("CARGO_BIN_EXE_nanoda_bin"))
        .arg(&cfg_path)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .expect("spawn nanoda_bin");

    child
        .stdin
        .take()
        .expect("stdin")
        .write_all(ndjson.as_bytes())
        .expect("write export stream");

    let output = child.wait_with_output().expect("wait nanoda_bin");
    let _ = std::fs::remove_file(&cfg_path);
    output
}

#[test]
fn rejects_nested_nonprefixed_ctor_shadow_false() {
    let out = run_nanoda_strict(BAD_SHADOW_FALSE_NDJSON);
    assert!(
        !out.status.success(),
        "SOUNDNESS REGRESSION: nanoda_bin accepted 0-axiom proof of False (`boom`) via nested constructor shadowing!\nstdout: {}\nstderr: {}",
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr),
    );
}

#[test]
fn accepts_valid_prefixed_nested_inductive() {
    let out = run_nanoda_strict(VALID_PREFIXED_NESTED_NDJSON);
    assert!(
        out.status.success(),
        "Valid prefixed nested inductive was unexpectedly rejected!\nstatus: {:?}\nstdout: {}\nstderr: {}",
        out.status,
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr),
    );
}

#[test]
fn accepts_valid_nonprefixed_nested_inductive() {
    let out = run_nanoda_strict(VALID_NONPREFIXED_NESTED_NDJSON);
    assert!(
        out.status.success(),
        "Valid non-prefixed nested inductive was unexpectedly rejected (compatibility regression)!\nstatus: {:?}\nstdout: {}\nstderr: {}",
        out.status,
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr),
    );
}
