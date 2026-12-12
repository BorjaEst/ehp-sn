# EHP-SN — Scientific Information Contracts and Interoperability Architecture

Stage 1 · Architectural interpretation · Existing scientific interfaces · Consumer-first design

## 1. The architecture I understand

The objective of EHP-SN is to establish a shared scientific information and interoperability layer that allows independently implemented research components to exchange, persist, validate, and consume scientific information without repeatedly implementing the same infrastructure.

The central distinction is between scientific meaning and the mechanisms used to represent and exchange that meaning.

`ehp_research` defines the scientific methods and the meaning of their data. `ehp_sn` provides the reusable mechanisms required for those methods to cooperate. Existing Python libraries should provide the underlying representations and algorithms whenever they already satisfy the requirements.

This is not a proposal to build a custom scientific ontology, a new schema language, or a mandatory class hierarchy for every research object.

It is an architecture in which contracts establish interoperability through well-defined public interfaces.

### 1.1 Four independent responsibilities

| Responsibility                           | Primary owner                           | Example                                                          |
| ---------------------------------------- | --------------------------------------- | ---------------------------------------------------------------- |
| Scientific semantics                     | `ehp_research`                          | Dagflow defines admissible graphs; Arena defines temporal replay |
| Data representation                      | Established libraries where appropriate | NetworkX graphs, NumPy arrays, Arrow tables                      |
| Interoperability and artifact management | `ehp_sn`                                | Common persistence, loading, references, validation plumbing     |
| Experiment composition and tracking      | Research workspace and MLflow           | `run.py` selects inputs, executes methods, logs results          |

The framework should know enough about common information types to operate on them. It should not need to know why a particular model predicts an observation or why one route constitutes the scientifically correct answer.

The scientific component defines that meaning through its implementation, specification, and validation rules.

### 1.2 UML — architectural dependency boundaries

\#chatgpt-mermaid-\_r_11l\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_11l\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_11l\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_11l\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_11l\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11l\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_11l\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_11l\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_11l\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_11l\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_11l\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_11l\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_11l\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_11l\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_11l\_ p{margin:0;}#chatgpt-mermaid-\_r_11l\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_11l\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_11l\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11l\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11l\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_11l\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_11l\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11l\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11l\_ .nodeLabel,#chatgpt-mermaid-\_r_11l\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11l\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_11l\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11l\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_11l\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11l\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_11l\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_11l\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_11l\_ .node rect,#chatgpt-mermaid-\_r_11l\_ .node circle,#chatgpt-mermaid-\_r_11l\_ .node ellipse,#chatgpt-mermaid-\_r_11l\_ .node polygon,#chatgpt-mermaid-\_r_11l\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_11l\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_11l\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_11l\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_11l\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_11l\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_11l\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_11l\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_11l\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_11l\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_11l\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_11l\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_11l\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_11l\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_11l\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_11l\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_11l\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_11l\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11l\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_11l\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11l\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_11l\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_11l\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_11l\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_11l\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_11l\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_11l\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_11l\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_11l\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_11l\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_11l\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_11l\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_11l\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«application»ResearchWorkspace+scientific methodology+configuration+experiment composition«interoperability library»EHPSN+artifact management+representation interfaces+serialization mechanisms+validation mechanisms«scientific library»EHPResearch+producers+tasks+models+scientific predicates«existing libraries»ScientificLibraries+NetworkX+NumPy+Arrow+PyTorch«tracking system»MLflow+experiments+runs+metricsselects and executesmanages artifactsrecords experimentsuses shared interfacesuses algorithmsreuses representations

This UML diagram expresses package-level dependencies; its classes are not proposed runtime singletons.

A key architectural property is that `ehp_research` depends on `ehp_sn`, not the reverse. `ehp_sn` therefore cannot require a Dagflow-specific or TEM-specific import to load a generic graph, persist an array, or inspect repository metadata.

However, scientific validation beyond the common representation must remain available through the scientific library.

## 2. What a scientific contract should mean

I would refine the definition as follows:

> A scientific information contract defines an interoperable representation and the guarantees required for a scientific component to produce, exchange, interpret, or consume that representation correctly.

A contract is not necessarily a serialized object or a Python class. It can be implemented through several complementary mechanisms.

For example, a graph contract may rely on NetworkX for the in-memory graph interface and serialization, while additionally specifying the identity and interpretation of nodes, admissible edge types, and the guarantees that a particular consumer requires.

The important distinction is between three levels.

| Level              | Question                                                                  | Example                                                            |
| ------------------ | ------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| Representation     | How is the information represented?                                       | `nx.DiGraph`, node-link JSON                                       |
| Scientific content | What does the information mean, and what makes it valid?                  | A Dagflow graph is acyclic and has the required terminal structure |
| Consumption        | Can this component use this information under its scientific assumptions? | Routebind can bind graph nodes to an observation vocabulary        |

These levels should interact without being collapsed into one universal object model.

### 2.1 Why an existing Python type is not sufficient

Consider:

```
import networkx as nxgraph = nx.DiGraph()graph.add_edges_from([(0, 1), (1, 2)])
```

NetworkX can tell us how many nodes the graph contains, whether it is directed, whether it is acyclic, and which nodes are reachable.

But `nx.DiGraph` alone does not establish whether this graph represents:

- A Dagflow semantic dependency structure.
- A physical navigation graph.
- A computational graph.
- A model architecture.
- A learned connectivity estimate.

The same representation can have different scientific meanings.

Consequently, the representation should be reused, while the scientific meaning remains explicit.

### 2.2 The minimum reusable information

For a scientific artifact to be exchanged safely between components, I expect the framework to need at least:

| Property                  | Purpose                                               |
| ------------------------- | ----------------------------------------------------- |
| Artifact reference        | Identify one persistent instance                      |
| Information contract      | Identify the meaning and expected interface           |
| Representation descriptor | Identify how the content is stored and loaded         |
| Scientific source         | Identify the producing methodology or external origin |
| Input dependencies        | Relate the output to exact upstream artifacts         |
| Integrity information     | Verify that the persisted content has not changed     |

This is not a demand for six separate Python classes. Several properties may coexist within one simple artifact descriptor.

Nor do they require inventing separate contract objects for every validation rule.

The smallest useful contract is the one that allows a producer to publish information and a consumer to retrieve and interpret it unambiguously.

## 3. Reuse the existing information model wherever possible

NetworkX provides a useful first example.

Its `node_link_data()` and `node_link_graph()` functions convert graph instances to and from JSON-compatible node-link representations. Those are documented public APIs. The serializer's options, including node and edge key names, must remain consistent when writing and reading.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://networkx.org&sz=32)

NetworkX 3.7 documentation

+1

A practical representation can therefore be:

```
import jsonimport networkx as nxgraph = nx.DiGraph()graph.add_edges_from([(0, 1), (1, 2)])with open("graph.json", "w", encoding="utf-8") as file:    json.dump(nx.node_link_data(graph), file)with open("graph.json", encoding="utf-8") as file:    restored = nx.node_link_graph(json.load(file))
```

There is no reason for EHP-SN to replace these functions with its own graph encoding.

There are nevertheless requirements that NetworkX does not automatically solve:

1. Declaring that the graph satisfies `simple-digraph/v1`.
2. Distinguishing the source graph from another scientifically different graph with identical topology.
3. Recording the producing scientific definition and configuration.
4. Managing persistent artifact identity and storage integrity.
5. Checking the additional requirements imposed by a consumer.

These are the appropriate places for EHP-SN contracts and scientific definitions to add behavior.

A further technical qualification is that NetworkX node-link JSON is not automatically a canonical content-addressed representation: attribute keys and supported value types must be constrained, and canonical ordering and encoding must be specified if deterministic content digests are required.

Thus, adopting an established representation does not eliminate the need for a precise storage profile.

## 4. Scientific data categories are roles, not inheritance requirements

I understand the principal categories as descriptions of what scientific results are used for.

| Artifact role | Typical information                                        |
| ------------- | ---------------------------------------------------------- |
| Resource      | External datasets, repository snapshots, generator outputs |
| Substrate     | Graphs, topology, observation fields                       |
| Task corpus   | Episodes, routing queries, task targets                    |
| Model         | Checkpoints and associated model state                     |
| Prediction    | Predicted quantities aligned with task cases               |
| Evaluation    | Metrics, comparisons, and diagnostic results               |
| Analysis      | Derived measurements and scientific interpretations        |
| Report        | Figures, tables, and published research outputs            |

They can share artifact-management operations without sharing an in-memory superclass.

A NetworkX graph and a PyTorch checkpoint do not need a common `ScientificData` object that attempts to expose `records`, `shape`, `features`, and `neighbors`.

Instead, artifact management should preserve the information needed to dispatch to an appropriate existing representation.

### UML — persistent artifacts and native representations

\#chatgpt-mermaid-\_r_12c\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_12c\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_12c\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_12c\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_12c\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_12c\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_12c\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_12c\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_12c\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_12c\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_12c\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_12c\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_12c\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_12c\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_12c\_ p{margin:0;}#chatgpt-mermaid-\_r_12c\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_12c\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_12c\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_12c\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_12c\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_12c\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_12c\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_12c\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_12c\_ .nodeLabel,#chatgpt-mermaid-\_r_12c\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_12c\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_12c\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_12c\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_12c\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_12c\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_12c\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_12c\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_12c\_ .node rect,#chatgpt-mermaid-\_r_12c\_ .node circle,#chatgpt-mermaid-\_r_12c\_ .node ellipse,#chatgpt-mermaid-\_r_12c\_ .node polygon,#chatgpt-mermaid-\_r_12c\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_12c\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_12c\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_12c\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_12c\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_12c\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_12c\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_12c\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_12c\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_12c\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_12c\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_12c\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_12c\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_12c\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_12c\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_12c\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_12c\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_12c\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_12c\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_12c\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_12c\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_12c\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_12c\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_12c\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_12c\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_12c\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_12c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_12c\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_12c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_12c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_12c\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_12c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_12c\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«persistent artifact»Artifact+reference+category+contract+representation«native type»GraphRepresentation+networkx graph«native type»ArrayRepresentation+NumPy ndarray«native type»DatasetRepresentation+Arrow table«native type»ModelRepresentation+PyTorch state«serialization mechanism»RepresentationCodec+encode()+decode()decoded usingsupportssupportssupportssupports

The relationships denote supported serialization strategies, not a proposal that one universal codec must understand every possible Python object.

The actual public API could expose much simpler functions or composition-based objects. The representation and storage contracts should be derived from real consumer usage first.

## 5. Substrate interoperability: the first concrete framework contract

The initial substrate layer offers an appropriate opportunity to establish this architecture.

There are three different scientific representations to support:

- Graph structure, represented by `simple-digraph/v1`.
- Spatial topology, represented by `raster-topology/v1`.
- Persistent categorical observations, represented by `categorical-field/v1`.

They do not need to share the same in-memory data type.

Instead, the framework should standardize the interfaces that permit downstream operations to interpret each representation consistently.

### 5.1 Dagflow: use NetworkX directly

Dagflow generates scientifically constrained directed graphs.

The producer can naturally use `nx.DiGraph` as its working representation. NetworkX supplies algorithms for graph properties and traversal. The scientific definition supplies the generation algorithm and stronger structural requirements.

A proposed producer-facing usage is:

```
import networkx as nxfrom ehp_research.substrates.dagflow import Dagflowgraph: nx.DiGraph = Dagflow.generate(configuration)assert nx.is_directed_acyclic_graph(graph)
```

This is illustrative consumer-first syntax, not an established API.

The key idea is that the result is already a standard graph object.

A downstream Routebind implementation should not need to convert it into a task-specific `DagflowGraph` wrapper merely to enumerate nodes or edges.

It may still require that the graph has the scientific properties expected of a semantic dependency graph.

### 5.2 Dungeon: use a raster representation

Dungeon has different requirements.

It transforms an external generator resource into a normalized spatial substrate. Its natural representation is likely to involve NumPy arrays for occupancy or traversability, combined with a precise description of the ambient domain and movement semantics.

However, a raster topology is more than an arbitrary two-dimensional boolean array.

Two arrays of identical shape may differ in:

- Coordinate orientation.
- Position enumeration.
- Boundary convention.
- Traversability encoding.
- Directedness.
- Movement neighborhood.
- Edge costs.

A consumer cannot safely infer these properties from `ndarray.shape`.

The shared raster-topology contract must therefore establish the relevant semantics in addition to specifying a suitable array representation.

For example, the native representation could be a NumPy array, while a small accompanying descriptor identifies row-column coordinates and grid4 adjacency.

It is not necessary to copy the entire raster into a NetworkX graph just because NetworkX already supports graphs. For grid-based applications, NumPy arrays and an explicit movement rule may be more compact and direct.

### 5.3 ObsField: observation mapping is not topology

ObsField generates a categorical observation assignment over an ambient domain.

Its central information is conceptually:

\\[ \phi:G'\rightarrow Obs \\]

where \\(G'\\) identifies ambient positions and \\(Obs\\) is the categorical vocabulary.

A suitable native representation may use an integer NumPy array, a vocabulary descriptor, and an ambient-domain definition.

Crucially, ObsField does not need to generate a traversability graph or know which positions will be selected by a future Arena episode.

That is consistent with Arena's specification: topology supplies physical states and transitions, while ObsField supplies observations to be restricted to traversable positions.&#x20;

arena.md

### 5.4 Compatibility between topology and observation field

The reusable framework can expose both representations without deciding whether they are scientifically compatible.

Compatibility is a relation between the specific inputs.

For Arena, the requirement is stronger than equal array dimensions: topology and ObsField must identify the same complete ambient coordinate domain, including position identities and boundary conventions.&#x20;

arena.md

For example:

```
# Proposed scientific composition, not a framework implementation.topology = repository.load(topology_ref)field = repository.load(observation_field_ref)environment = Arena.compose(    topology=topology,    observation_field=field,)
```

I interpret `Arena.compose()` as a scientific operation supplied by `ehp_research`. It would validate the compatibility relation and produce task-local composed information.

It need not publish a separate substrate artifact merely because two inputs are composed.

### 5.5 UML — corrected resource and substrate relations

\#chatgpt-mermaid-\_r_133\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_133\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_133\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_133\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_133\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_133\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_133\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_133\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_133\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_133\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_133\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_133\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_133\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_133\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_133\_ p{margin:0;}#chatgpt-mermaid-\_r_133\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_133\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_133\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_133\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_133\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_133\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_133\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_133\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_133\_ .nodeLabel,#chatgpt-mermaid-\_r_133\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_133\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_133\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_133\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_133\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_133\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_133\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_133\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_133\_ .node rect,#chatgpt-mermaid-\_r_133\_ .node circle,#chatgpt-mermaid-\_r_133\_ .node ellipse,#chatgpt-mermaid-\_r_133\_ .node polygon,#chatgpt-mermaid-\_r_133\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_133\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_133\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_133\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_133\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_133\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_133\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_133\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_133\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_133\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_133\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_133\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_133\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_133\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_133\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_133\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_133\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_133\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_133\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_133\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_133\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_133\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_133\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_133\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_133\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_133\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_133\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_133\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_133\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_133\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_133\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_133\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_133\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_133\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_133\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_133\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_133\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_133\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_133\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_133\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_133\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_133\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_133\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_133\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_133\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_133\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_133\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_133\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_133\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_133\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_133\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_133\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_133\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_133\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_133\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«external integration»DungeonGenIntegration+generate resource()«external integration»MazeNDIntegration+generate resource()«external integration»FlaitenbergerIntegration+acquire resource()«substrate producer»Dungeon+normalize resource()«substrate producer»Dagflow+generate graph()«substrate producer»ObsField+generate field()«persistent resource»ResourceArtifact«substrate content»RasterTopology«substrate content»SimpleDigraph«substrate content»CategoricalField«task producer»Arena«task producer»MazeHardgeneratesconsumes DungeonGenoutputproducesproduces native outputproduces source materialconsumes source problemsproducesproducesconsumesconsumes

This is a dependency/production diagram using UML classes to label component roles. Separate `ResourceArtifact` instances are implied for each external integration; the diagram does not assert that their native payloads have identical content contracts.

One correction is important here: Maze-ND should not be represented as a raster-topology producer merely because its external library produces mazes. Under the revised architecture, it produces an external resource. A separate, explicitly defined normalization operation would be required before its output could be advertised as `raster-topology/v1`.

Similarly, the MazeHard source-reproduction route should consume its Flaitenberger resource directly, rather than depending on an artificial intermediate topology artifact.

The existing MazeHard draft still describes a separate generic topology-parent route and Maze-ND-associated source reproduction. Those are draft provisions that require reconciliation with the corrected architecture, not evidence that the new path is already implemented.&#x20;

mazehard.md

mazehard.md

## 6. Task corpora: use established dataset interfaces

The next interoperability boundary is between a scientific task producer and the code that consumes its corpus.

For this layer, Arrow-backed datasets and PyTorch dataset interfaces are relevant, but they address different problems.

Apache Arrow and Hugging Face Datasets provide typed storage, nested feature definitions, and efficient access to record-oriented data. PyTorch `Dataset` and `DataLoader` provide sample access and batching mechanisms.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com&sz=32)

GitHub

+2

None of these tools defines the temporal or mathematical meaning of an EHP-SN task.

### 6.1 What the four task specifications actually share

The uploaded task drafts establish a useful common structure:

| Task      | Logical record                       | Shared context                                | Model-facing characteristic              |
| --------- | ------------------------------------ | --------------------------------------------- | ---------------------------------------- |
| Arena     | One complete replay episode          | Composed environment                          | Action-observation sequence              |
| MazeHard  | One start-goal problem               | Maze environment                              | Fully visible spatial problem            |
| Routebind | One semantic routing query           | Spatial environment and hidden semantic law   | Visible spatial structure                |
| Prospect  | One memory-conditioned routing query | Acquired memory, environment and semantic law | Memory and query, with topology withheld |

These are scientifically different records. The corpus layer should not force them into identical feature names or a universal `X, y` pair.

Their common operations are more mechanical:

- Enumerate or access logical records.
- Resolve corpus-local shared resources.
- Preserve field schemas and logical record identities.
- Represent partitions when defined.
- Load subsets without redefining task meaning.
- Supply data to task-model bindings.
- Persist and retrieve content through the artifact repository.

### 6.2 Example: a logical Arena record

Arena defines a sequence of observations and actions plus privileged trajectory and revisit truth.

The current draft contains an important inconsistency: its conceptual sequence uses \\(T\\) actions, including the initialization action, while the logical record table declares an `action` array of length \\(T-1\\).&#x20;

arena.md

arena.md

This cannot be settled by choosing an Arrow schema.

The scientific definition must first resolve whether storage follows:

\\[ a_t : g'\_{t-1}\rightarrow g'\_t,\qquad t=1,\ldots,T-1 \\]

with a separate initialization convention, or another explicit indexing mapping.

Only then can a stable dataset representation be defined.

The generic dataset layer can represent an array of length \\(T\\) or \\(T-1\\). It cannot decide which one is scientifically correct.

### 6.3 Shared resources are not optional merely because the dataset is tabular

A corpus such as Routebind is not simply a table of independent examples.

Its records may refer to shared environment entries, a corpus-level semantic graph, and a graph-to-observation binding. The specification requires those resources to remain available for corpus-local validation while hiding the semantic law from the model.&#x20;

routebind.md

Prospect additionally materializes required acquired-memory entries in a corpus-local memory table. Ordinary consumption must not require fetching an unrelated external memory bank.&#x20;

prospect.md

This means that simply choosing `datasets.Dataset` is not enough to establish the complete corpus interface.

A logical corpus may need record tables and shared resources, with references between them.

Arrow/Parquet can be used for the record tables. The artifact representation must also preserve the relationships and accompanying resources.

The framework should supply reusable mechanics for this; the task defines what each resource means.

### 6.4 UML — corpus representation and consumption

\#chatgpt-mermaid-\_r_13c\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_13c\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_13c\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_13c\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_13c\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_13c\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_13c\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_13c\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_13c\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_13c\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_13c\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_13c\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_13c\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_13c\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_13c\_ p{margin:0;}#chatgpt-mermaid-\_r_13c\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_13c\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_13c\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_13c\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_13c\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_13c\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_13c\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_13c\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_13c\_ .nodeLabel,#chatgpt-mermaid-\_r_13c\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_13c\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_13c\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_13c\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_13c\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_13c\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_13c\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_13c\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_13c\_ .node rect,#chatgpt-mermaid-\_r_13c\_ .node circle,#chatgpt-mermaid-\_r_13c\_ .node ellipse,#chatgpt-mermaid-\_r_13c\_ .node polygon,#chatgpt-mermaid-\_r_13c\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_13c\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_13c\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_13c\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_13c\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_13c\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_13c\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_13c\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_13c\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_13c\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_13c\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_13c\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_13c\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_13c\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_13c\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_13c\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_13c\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_13c\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_13c\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_13c\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_13c\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_13c\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_13c\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_13c\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_13c\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_13c\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_13c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_13c\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_13c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_13c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_13c\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_13c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_13c\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«persistent artifact»TaskCorpus+artifact_ref+task_contract«standard dataset interface»RecordCollection+length+get record+select records«corpus-local content»SharedResources+environments+semantic context+memory when required«scientific adapter»TaskModelBinding+encode input+interpret prediction«standard consumer interface»PyTorchDataset+ len ()+ getitem ()«PyTorch»DataLoadercontainsresolvesconsumesexposesiterates

The diagram does not prescribe that `TaskCorpus` or `SharedResources` become Python base classes. It identifies the persistent logical structure and a possible model-facing API.

The useful interoperability boundary is that the scientific task produces a complete logical corpus, while a separate binding exposes that corpus using a standard computational dataset interface.

## 7. Model bindings: reuse mechanics without erasing scientific distinctions

The four task specifications demonstrate why task-to-model compatibility is not equivalent to reading arrays of the correct shape.

Their information-access regimes differ materially.

### 7.1 Arena–TEM

Arena owns replay semantics, observations, actions, and task truth.

Its binding section assigns input encoding and output interpretation to `InputAdapter` and `OutputAdapter` interfaces, while recurrent unrolling and reset behavior belong to training. The structural-prior pathway must not receive the current observation, even though another TEM prediction pathway may use it.&#x20;

arena.md

A consumer-oriented interface could be:

```
# Candidate API, not an implemented public contract.corpus = repository.load(arena_ref)dataset = ArenaTEMDataset(    corpus=corpus,    pathway="structural_prior",)sample = dataset[0]
```

The resulting sample must include only information allowed for that pathway.

A generic dataset reader can manage record access, but it must not indiscriminately pass all record fields to the model.

### 7.2 MazeHard–HRM

MazeHard exposes the complete maze problem, start, and goal. Its route targets must remain separate from input information.

The specification distinguishes the natural spatial problem from the flattened HRM representation: the canonical reproduction profile is \\(30\times30=900\\) positions, but flattening, token encoding, and model-native shapes remain binding concerns.&#x20;

mazehard.md

mazehard.md

Thus:

```
corpus = repository.load(mazehard_ref)dataset = MazeHardHRMDataset(    corpus=corpus,    encoding=hrm_encoding,)
```

The binding can transform the spatial problem into model-native tokens without redefining MazeHard's shortest-route truth.

### 7.3 Routebind and Prospect

Routebind makes topology and observation placement visible, while hiding the semantic transition law. Prospect withholds the current environment's topology and observation placement, instead exposing acquired memory and query information.&#x20;

routebind.md

prospect.md

Both can share route-oracle mathematics, but they cannot safely share an unrestricted input adapter.

This is a case where scientific information-access policy constrains interoperability, even when target representation and model architecture appear compatible.

### 7.4 What can actually move into `ehp_sn`?

| Mechanism                               | Reusable in `ehp_sn`?                           | Scientific responsibility                      |
| --------------------------------------- | ----------------------------------------------- | ---------------------------------------------- |
| Load Arrow records                      | Yes                                             | None beyond representation rules               |
| Resolve shared-resource references      | Yes                                             | Meaning of each resource stays task-specific   |
| Select partitions                       | Yes                                             | Leakage and novelty rules remain scientific    |
| Pad and batch variable-length data      | Yes, potentially through standard libraries     | Admissible masks and sequence interpretation   |
| Encode arbitrary categorical values     | Reusable mechanism                              | Vocabulary and observation meaning             |
| Withhold privileged channels            | Reusable filtering mechanism                    | Allowed access policy is task/binding-specific |
| Construct TEM recurrent state           | No                                              | TEM implementation/training                    |
| Construct HRM model tokens              | Model-specific unless a shared encoding emerges | HRM binding                                    |
| Evaluate Routebind product-state routes | No                                              | Scientific task/evaluation implementation      |
| Apply scientific metrics                | Generic accumulation is reusable                | Metric definition and correctness criterion    |

The goal should be to eliminate repeated mechanical transformation code, not to eliminate scientifically necessary adapters.

## 8. Structural validity, scientific validity, and consumer compatibility

I see three independently necessary verification boundaries.

Representation validity: Can the stored object be decoded correctly?

For example, node-link JSON reconstructs the expected directed graph or an Arrow table has the declared field types.

Scientific validity: Does the object satisfy the producer's scientific definition?

For example, Dagflow's graph invariants or Arena's transition and temporal-alignment rules.

Consumption compatibility: Is the object valid for this particular operation or model binding?

For example, Routebind's node-to-observation bijection or Prospect's acquired-memory qualification.

These should not be merged into one `is_valid()` boolean without context.

A structurally valid NetworkX graph might violate Dagflow semantics.

A scientifically valid Dagflow graph might have the wrong number of semantic nodes for a Routebind observation vocabulary.

A valid Arena corpus might still be fed into a model through an adapter that leaks physical positions.

Those are different failures and should be reported at the boundary where they occur.

### 8.1 Proposed validation flow

Scientific consumerScientific validatorehp_sn repositoryStandard representationScientific producerScientific consumerScientific validatorehp_sn repositoryStandard representationScientific producer#chatgpt-mermaid-\_r_143\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_143\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_143\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_143\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_143\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_143\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_143\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_143\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_143\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_143\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_143\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_143\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_143\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_143\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_143\_ p{margin:0;}#chatgpt-mermaid-\_r_143\_ .actor{stroke:rgb(31, 78, 148);fill:rgb(9, 23, 44);stroke-width:1;}#chatgpt-mermaid-\_r_143\_ rect.actor.outer-path[data-look="neo"]{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_143\_ rect.note[data-look="neo"]{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_143\_ text.actor>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_143\_ .actor-line{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_143\_ .innerArc{stroke-width:1.5;stroke-dasharray:none;}#chatgpt-mermaid-\_r_143\_ .messageLine0{stroke-width:1.5;stroke-dasharray:none;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_143\_ .messageLine1{stroke-width:1.5;stroke-dasharray:2,2;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_143\_ [id$="-arrowhead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_143\_ .sequenceNumber{fill:#505050;}#chatgpt-mermaid-\_r_143\_ [id$="-sequencenumber"]{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_143\_ [id$="-crosshead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_143\_ .messageText{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_143\_ .labelBox{stroke:rgba(255, 255, 255, 0.15);fill:rgb(0, 0, 0);filter:none;}#chatgpt-mermaid-\_r_143\_ .labelText,#chatgpt-mermaid-\_r_143\_ .labelText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_143\_ .loopText,#chatgpt-mermaid-\_r_143\_ .loopText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_143\_ .sectionTitle,#chatgpt-mermaid-\_r_143\_ .sectionTitle>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_143\_ .loopLine{stroke-width:2px;stroke-dasharray:2,2;stroke:rgba(255, 255, 255, 0.15);fill:rgba(255, 255, 255, 0.15);}#chatgpt-mermaid-\_r_143\_ .note{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_143\_ .noteText,#chatgpt-mermaid-\_r_143\_ .noteText>tspan{fill:rgb(237, 237, 237);stroke:none;font-weight:normal;}#chatgpt-mermaid-\_r_143\_ .activation0{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_143\_ .activation1{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_143\_ .activation2{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_143\_ .actorPopupMenu{position:absolute;}#chatgpt-mermaid-\_r_143\_ .actorPopupMenuPanel{position:absolute;fill:rgb(9, 23, 44);box-shadow:0px 8px 16px 0px rgba(0,0,0,0.2);filter:drop-shadow(3px 5px 2px rgb(0 0 0 / 0.4));}#chatgpt-mermaid-\_r_143\_ .actor-man circle,#chatgpt-mermaid-\_r_143\_ line{fill:rgb(9, 23, 44);stroke-width:2px;}#chatgpt-mermaid-\_r_143\_ g rect.rect{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_143\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_143\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_143\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_143\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_143\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_143\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_143\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_143\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_143\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_143\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_143\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_143\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_143\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_143\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_143\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_143\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_143\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_143\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}Produce native object1Validate scientific invariants2Scientific validation result3Publish object with contract4Encode using supported format5Encoded content6Artifact reference7Load artifact reference8Decode stored content9Native object10Loaded object and descriptor11Check consumption compatibility12Compatibility result13Execute scientific operation14

This deliberately leaves open whether a scientific producer supplies a prevalidated result, a validator callback, or another explicitly associated scientific definition during publication.

The crucial separation is between generic persistence and scientific decisions.

A published artifact must not automatically be described as scientifically validated merely because its file checksum matches.

### 8.2 What should EHP-SN report?

A practical validation result can start small:

```
# Provisional public shape.result = validate_dagflow(graph)if not result.ok:    raise ValueError(result.errors)
```

A result should identify the validation context and actionable failures. More elaborate per-rule evidence is justified only when needed for scientific auditability, reproducibility, or incremental validation.

There is no immediate requirement for a database of every rule, a general predicate interpreter, or an inheritance hierarchy of validation concerns.

One distinction must remain: a complete scientific validation and a sampled validation do not support the same claim.

## 9. Operation definitions and artifact dependencies

A shared information interface is not sufficient if the framework loses the relationships between scientific operations.

Suppose Dungeon consumes DungeonGen output and produces normalized topology. Later Arena consumes that topology and ObsField to generate replay episodes.

The repository must be able to identify those concrete dependencies.

This does not require a custom workflow engine.

### 9.1 UML — scientific operation and artifact relationships

\#chatgpt-mermaid-\_r_14j\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_14j\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_14j\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_14j\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_14j\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_14j\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_14j\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_14j\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_14j\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_14j\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_14j\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_14j\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_14j\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_14j\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_14j\_ p{margin:0;}#chatgpt-mermaid-\_r_14j\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_14j\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_14j\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_14j\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_14j\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_14j\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_14j\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_14j\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_14j\_ .nodeLabel,#chatgpt-mermaid-\_r_14j\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_14j\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_14j\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_14j\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_14j\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_14j\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_14j\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_14j\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_14j\_ .node rect,#chatgpt-mermaid-\_r_14j\_ .node circle,#chatgpt-mermaid-\_r_14j\_ .node ellipse,#chatgpt-mermaid-\_r_14j\_ .node polygon,#chatgpt-mermaid-\_r_14j\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_14j\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_14j\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_14j\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_14j\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_14j\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_14j\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_14j\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_14j\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_14j\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_14j\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_14j\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_14j\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_14j\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_14j\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_14j\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_14j\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_14j\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_14j\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_14j\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_14j\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_14j\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_14j\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_14j\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_14j\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_14j\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_14j\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_14j\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_14j\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_14j\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_14j\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_14j\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_14j\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«ehp_research implementation»ScientificOperation+execute«ehp_sn infrastructure»ArtifactRepository+resolve+publish«persistent metadata»ArtifactDescriptor+artifact_ref+contract_ref+representation«provenance»OperationRecord+operation_ref+implementation+effective_settings«semantic input role»InputBinding+role+artifact_ref«semantic output role»OutputBinding+role+artifact_refusesmanagesrecordsrecordsdescribes execution ofidentifies inputidentifies output

The important reusable concept is the semantic role of each input and output.

For example, an Arena execution has a `topology` input and an `observation_field` input. Those are not interchangeable, even if both are stored using arrays.

An operation record can therefore preserve:

```
inputs = {    "topology": topology_ref,    "observation_field": field_ref,}
```

without inventing a general scientific workflow language.

This also allows resource acquisition, task generation, model training, and evaluation to share basic lineage mechanics.

### 9.2 Operation invocations do not need to be MLflow runs

A scientific operation can be called directly from Python, a unit test, a notebook, or an MLflow experiment methodology.

MLflow remains responsible for experiment/run tracking. EHP-SN can maintain its independent artifact references and any necessary production lineage.

The same published scientific artifact can subsequently be consumed in multiple tracked experiments.

This preserves the architecture established for the research workspace.

## 10. A critical distinction: not every native scientific object belongs in the artifact repository

One potential source of overengineering is treating every object exchanged between Python functions as a new persistent scientific artifact.

I do not think that is necessary.

Consider a graph generated by Dagflow:

```
graph = Dagflow.generate(configuration)
```

The result may be an ordinary in-memory `nx.DiGraph`.

The same graph may later be persisted:

```
graph_ref = repository.publish(    graph,    contract="simple-digraph/v1",)
```

Or it may be consumed immediately:

```
query = Routebind.prepare_semantic_graph(graph)
```

Both are useful operations.

The shared representation contract should apply to either path, but persistent artifact identity only becomes relevant when the scientific object is published.

The main distinction is:

| Concept                           | Lifetime                                 | Example                        |
| --------------------------------- | ---------------------------------------- | ------------------------------ |
| Native scientific value           | In-memory computation                    | `nx.DiGraph`                   |
| Scientific content representation | Common interpretation and encoding rules | `simple-digraph/v1`            |
| Published scientific artifact     | Durable repository object                | Exact graph artifact reference |
| Consumer-specific binding         | Particular use of the scientific value   | Graph-to-observation bijection |

Therefore, `ArtifactRepository` should not be the only way for scientific components to exchange data.

Direct Python usage must remain possible.

This also means that a scientific definition may generate several intermediate representations without publishing each one separately.

## 11. The minimum initial `ehp_sn` surface

For Stage 1, I would derive a small set of public interfaces from Dagflow and then test whether they generalize to Dungeon and ObsField.

| API responsibility | Intended consumer behavior                          | Existing technology                            |
| ------------------ | --------------------------------------------------- | ---------------------------------------------- |
| Representation     | Work with native scientific values                  | NetworkX, NumPy                                |
| Serialization      | Encode/decode supported scientific representations  | NetworkX JSON, NumPy storage, Arrow            |
| Artifact reference | Address exact persistent content                    | EHP-SN-owned reference                         |
| Repository         | Publish, load, verify persistent artifacts          | EHP-SN storage abstraction                     |
| Descriptor         | Identify content contract and representation        | Lightweight structured metadata                |
| Validation         | Report scientific checks and errors                 | Scientific validators using existing libraries |
| Provenance         | Preserve input/output artifact references and roles | Simple execution metadata                      |

These are responsibilities, not seven mandatory Python classes.

The initial public imports might be as small as:

```
from ehp_sn import ArtifactRepository, ArtifactRef
```

Additional APIs should be justified by actual usage rather than a desire to anticipate every scientific application.

### 11.1 What I would not implement initially

I would exclude a generic `ScientificContract` inheritance hierarchy, an executable contract DSL, automatic conversion between arbitrary scientific formats, an application-wide producer registry, a universal scientific-operation runner, and a duplicate MLflow tracking service.

I would also avoid wrappers such as `EHPGraph` if they merely forward NetworkX methods.

A wrapper becomes justified when it enforces a stable interface that the underlying representation does not provide, or when abstraction from that library is a demonstrated requirement.

## 12. Consumer-first design: Dagflow as the initial vertical slice

The development sequence should begin with the desired usage, not with the repository implementation.

### 12.1 Producer usage

```
from ehp_research.substrates.dagflow import Dagflowgraph = Dagflow.generate(configuration)
```

The expected result is a standard scientific value.

For Dagflow, NetworkX is a reasonable candidate.

### 12.2 Persistent usage

```
from ehp_sn import ArtifactRepositoryrepository = ArtifactRepository(...)graph_ref = repository.publish(    graph,    contract="simple-digraph/v1",)
```

The framework should be responsible for encoding, storing, identifying, and retrieving the scientific content.

The producer's scientific rules remain under `ehp_research`.

### 12.3 Consumer usage

```
graph = repository.load(graph_ref)routebind_corpus = Routebind.generate(    semantic_graph=graph,    topology=topology,    observation_field=field,    configuration=configuration,)
```

The downstream operation should receive a usable scientific representation, not a filesystem path or a generic manifest requiring hand-written decoding.

The fact that the value came from a repository should ideally not affect the scientific algorithm.

### 12.4 Public API extraction

After the consumer source is accepted, the necessary common API can be specified precisely.

For example, publication and loading must settle representation selection, contract association, scientific validation responsibilities, returned types, and error behavior.

Only then should public API tests and implementation follow.

This maintains the established sequence: consumer source → public API → framework tests → framework implementation → refinement.

## 13. Architectural issues that still require explicit decisions

The simplification is appropriate, but it does not eliminate every semantic question. Several issues exposed by the four specifications need precise decisions.

| Issue                            | Consequence                                                                                                                    |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Arena action indexing            | Must resolve the \\(T\\) versus \\(T-1\\) representation before defining the canonical sequence interface                      |
| MazeHard source reproduction     | Must distinguish the direct Flaitenberger import path from independently generated topology-based tasks                        |
| Routebind semantic graph binding | Cannot infer observation identities from equal-looking node IDs                                                                |
| Prospect acquired memory         | Must preserve exact environment correspondence and acquisition qualification without imposing a universal memory tensor format |
| Task-model information access    | Must prevent privileged truth from entering model inputs                                                                       |
| Artifact serialization           | Must distinguish reversible encoding from canonical content identity                                                           |
| Scientific validation            | Must distinguish structural checks from scientifically complete correctness guarantees                                         |

The first five are scientific concerns. Their rules belong in `ehp_research` and the applicable specifications.

The last two have a substantial reusable-infrastructure component and therefore influence `ehp_sn` directly.

A further point about Routebind deserves attention: the current draft simultaneously describes the goal observation identity as part of the public query and lists it under privileged information. Its consumer-facing goal representation must be specified consistently before implementing an access-restricting adapter.&#x20;

routebind.md

routebind.md

## 14. Consolidated architecture

\#chatgpt-mermaid-\_r_16k\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_16k\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_16k\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_16k\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_16k\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_16k\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_16k\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_16k\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_16k\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_16k\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_16k\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_16k\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_16k\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_16k\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_16k\_ p{margin:0;}#chatgpt-mermaid-\_r_16k\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_16k\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_16k\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_16k\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_16k\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_16k\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_16k\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_16k\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_16k\_ .nodeLabel,#chatgpt-mermaid-\_r_16k\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_16k\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_16k\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_16k\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_16k\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_16k\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_16k\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_16k\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_16k\_ .node rect,#chatgpt-mermaid-\_r_16k\_ .node circle,#chatgpt-mermaid-\_r_16k\_ .node ellipse,#chatgpt-mermaid-\_r_16k\_ .node polygon,#chatgpt-mermaid-\_r_16k\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_16k\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_16k\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_16k\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_16k\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_16k\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_16k\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_16k\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_16k\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_16k\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_16k\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_16k\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_16k\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_16k\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_16k\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_16k\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_16k\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_16k\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_16k\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_16k\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_16k\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_16k\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_16k\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_16k\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_16k\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_16k\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_16k\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_16k\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_16k\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_16k\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_16k\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_16k\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_16k\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«application»Workspace+compose experiments+select configurations+execute research«scientific implementations»EHPResearch+generate+validate scientific meaning+train+evaluate«shared infrastructure»EHPSN+represent+serialize+persist+resolve+verify«standard representations»NativeScientificValues+NetworkX graphs+NumPy arrays+Arrow datasets+PyTorch state«persistent results»ScientificArtifacts+exact references+content contracts+dependencies«experiment tracking»MLflow+experiments+runs+metricsinvokesusesrecordsproduces and consumesusesencodes and decodesmanagesrecords references

The architectural invariant I understand is:

Scientific components exchange standard native representations under explicit scientific information contracts. EHP-SN supplies the shared mechanics for those contracts, while EHP Research retains responsibility for scientific semantics.

That implies several concrete boundaries.

Dagflow should be able to produce a NetworkX graph without introducing an EHP-SN-specific graph class. Dungeon and ObsField should be able to use suitable array-based representations while preserving their separate spatial meanings.

Arena, MazeHard, Routebind, and Prospect should publish self-contained logical corpora that can be loaded through shared dataset mechanics. Model bindings should reuse generic batching and encoding facilities while retaining task-specific access restrictions and model-specific computational requirements.

Resources such as DungeonGen, Maze-ND, and Flaitenberger should enter through concrete integrations without forcing their native outputs into an incompatible substrate contract.

The research workspace should then be able to compose all these components using direct Python imports, and MLflow should record their executions without becoming the authority for scientific artifact identity.

Finally, the framework must not interpret “thin” as “scientifically unverified.” It should minimize custom infrastructure while retaining the distinctions required for correct scientific interpretation, compatibility, persistence, and reproducibility.

I would use Dagflow's native graph representation, publication, and consumption as the first end-to-end contract test. Dungeon and ObsField would follow as independent checks that the initial infrastructure is genuinely reusable rather than accidentally specific to NetworkX.
