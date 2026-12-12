# EHP-SN — Unified Scientific Artifact Architecture

Stage 1 · Conceptual architecture · Revised design

## 1. The architectural foundation

EHP-SN is a library-based, artifact-oriented scientific research system.

Its fundamental purpose is to support reproducible scientific operations that consume and produce persistent, verifiable artifacts under explicit scientific contracts.

The system is not fundamentally divided into a fixed sequence of data generation, task construction, training, evaluation, analysis, and reporting. Those are categories of research activity, not mandatory execution stages.

Instead, EHP-SN consists of a network of scientific operations whose dependencies are expressed through artifacts.

Three principles define this architecture:

1. Artifacts are persistent scientific results. They have identity, content, provenance, and declared contracts.
2. Scientific operations define transformations. Each operation declares the inputs it requires, the behavior it performs, and the outputs it produces.
3. Contracts establish interoperability. An operation consumes an artifact because it satisfies the required scientific contract, not because it originated from a particular producer.

The implementation is organized into two reusable Python libraries and a consuming research workspace. A public CLI, CLI registry, or global orchestration subsystem is not required.

### 1.1 UML package architecture

\#chatgpt-mermaid-\_r_ov\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_ov\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_ov\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_ov\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_ov\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ov\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_ov\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_ov\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_ov\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_ov\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_ov\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_ov\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_ov\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_ov\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_ov\_ p{margin:0;}#chatgpt-mermaid-\_r_ov\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_ov\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_ov\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ov\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ov\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_ov\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_ov\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ov\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ov\_ .nodeLabel,#chatgpt-mermaid-\_r_ov\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ov\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_ov\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ov\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ov\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ov\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ov\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ov\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_ov\_ .node rect,#chatgpt-mermaid-\_r_ov\_ .node circle,#chatgpt-mermaid-\_r_ov\_ .node ellipse,#chatgpt-mermaid-\_r_ov\_ .node polygon,#chatgpt-mermaid-\_r_ov\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_ov\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_ov\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_ov\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_ov\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_ov\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_ov\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_ov\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_ov\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_ov\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_ov\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_ov\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_ov\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_ov\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_ov\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_ov\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_ov\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_ov\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ov\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_ov\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ov\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_ov\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_ov\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_ov\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_ov\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_ov\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_ov\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_ov\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_ov\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_ov\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ov\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_ov\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ov\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}ResearchWorkspaceEhpSnEhpResearch«application»ResearchApplicationSelects scientific definitionsSupplies configurationComposes artifact workflows«library»FrameworkLibraryOperation contractsArtifact managementPersistence and provenanceShared scientific contracts«library»ScientificLibraryResource integrationsSubstrate definitionsTask definitionsModels and evaluationsAnalyses and reportsusesusesdepends on

UML package-level dependency view expressed with class notation. Arrows indicate software dependencies, not scientific execution order.

### Scope A — `ehp_sn`

The generic framework library defines capabilities that are meaningful independently of any particular scientific experiment.

It owns the shared operation boundary, artifact management, identity, persistence, integrity, and provenance mechanics.

It also provides the reusable contracts that scientific producers and consumers depend upon.

It does not know the scientific meaning of a dungeon, cognitive map, graph terminal, maze solution, navigation trajectory, or neural-network prediction.

### Scope B — `ehp_research`

The scientific library contains the reusable definitions that determine scientific behavior.

Examples include DungeonGen integration, Dungeon topology transformation, Dagflow graph generation, ObsField observation generation, Arena task construction, MazeHard task construction, TEM and HRM models, and scientific evaluation methods.

It depends on `ehp_sn` contracts, but remains responsible for interpreting domain-specific data and enforcing scientific invariants.

### Scope C — Research workspace

The workspace is the consuming application.

It selects scientific definitions, configures operations, binds upstream artifacts, and organizes experiments.

It can invoke the Python libraries directly. It does not need to instantiate an application-wide registry or use a CLI to perform scientific work.

A workspace may also be an entirely separate repository depending on installed versions of both packages.

## 2. The central model: scientific operations and artifacts

The basic abstraction is a directed scientific dependency graph.

\#chatgpt-mermaid-\_r_p8\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_p8\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_p8\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_p8\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_p8\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p8\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_p8\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_p8\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_p8\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_p8\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_p8\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_p8\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_p8\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_p8\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_p8\_ p{margin:0;}#chatgpt-mermaid-\_r_p8\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p8\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p8\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p8\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_p8\_ .label text,#chatgpt-mermaid-\_r_p8\_ span{fill:rgb(237, 237, 237);color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p8\_ .node rect,#chatgpt-mermaid-\_r_p8\_ .node circle,#chatgpt-mermaid-\_r_p8\_ .node ellipse,#chatgpt-mermaid-\_r_p8\_ .node polygon,#chatgpt-mermaid-\_r_p8\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_p8\_ .rough-node .label text,#chatgpt-mermaid-\_r_p8\_ .node .label text,#chatgpt-mermaid-\_r_p8\_ .image-shape .label,#chatgpt-mermaid-\_r_p8\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_p8\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_p8\_ .rough-node .label,#chatgpt-mermaid-\_r_p8\_ .node .label,#chatgpt-mermaid-\_r_p8\_ .image-shape .label,#chatgpt-mermaid-\_r_p8\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_p8\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_p8\_ .root .anchor path{fill:rgb(175, 175, 175)!important;stroke-width:0;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_p8\_ .arrowheadPath{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_p8\_ .edgePath .path{stroke:rgb(175, 175, 175);stroke-width:1px;}#chatgpt-mermaid-\_r_p8\_ .flowchart-link{stroke:rgb(175, 175, 175);fill:none;}#chatgpt-mermaid-\_r_p8\_ .edgeLabel{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_p8\_ .edgeLabel p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_p8\_ .edgeLabel rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_p8\_ .labelBkg{background-color:rgba(0, 0, 0, 0.5);}#chatgpt-mermaid-\_r_p8\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_p8\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p8\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p8\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(48, 48, 48);border:1px solid rgba(255, 255, 255, 0.15);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_p8\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_p8\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_p8\_ .icon-shape,#chatgpt-mermaid-\_r_p8\_ .image-shape{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_p8\_ .icon-shape p,#chatgpt-mermaid-\_r_p8\_ .image-shape p{background-color:rgb(0, 0, 0);padding:2px;}#chatgpt-mermaid-\_r_p8\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_p8\_ .image-shape .label rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_p8\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_p8\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_p8\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_p8\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_p8\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_p8\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_p8\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p8\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_p8\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p8\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-\_r_p8\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-\_r_p8\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_p8\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_p8\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-\_r_p8\_ .node rect,#chatgpt-mermaid-\_r_p8\_ .node circle,#chatgpt-mermaid-\_r_p8\_ .node ellipse,#chatgpt-mermaid-\_r_p8\_ .node polygon,#chatgpt-mermaid-\_r_p8\_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_p8\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_p8\_ .node.mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_p8\_ .edgePaths .flowchart-link{stroke:rgb(175, 175, 175);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_p8\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_p8\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}Artifact AArtifact BScientific operationScientific operationArtifact CArtifact DScientific operationArtifact Einput role 1input role 2

Conceptual scientific dependency graph. The operation nodes express transformations; artifact nodes express persistent, addressable results.

This model deliberately permits an operation to have zero, one, or multiple artifact inputs, and zero, one, or multiple materialized outputs.

For example, a generator can create a substrate without an upstream scientific artifact. A task builder can combine several inputs. Training can produce a checkpoint and a training-history artifact. Validation can inspect an artifact without publishing a new one.

The framework must not require all these activities to conform to a fixed pipeline.

### 2.1 Scientific operation categories

The following categories describe possible scientific behavior. They do not imply different framework base classes.

| Operation category        | Example                          | Observable result                       |
| ------------------------- | -------------------------------- | --------------------------------------- |
| External generation       | DungeonGen, Maze-ND              | Managed resource artifact               |
| External acquisition      | Flaitenberger                    | Managed resource artifact               |
| Substrate generation      | Dagflow, ObsField                | Substrate artifact                      |
| Scientific transformation | Dungeon                          | Substrate artifact                      |
| Task construction         | Arena, MazeHard                  | Task corpus artifact                    |
| Model training            | TEM, HRM training                | Model and training artifacts            |
| Model inference           | Applying a trained model         | Prediction artifacts or values          |
| Evaluation                | Performance computation          | Evaluation artifact                     |
| Analysis                  | Generalization or error analysis | Analysis artifact                       |
| Reporting                 | Research result compilation      | Report artifact                         |
| Validation                | Contract conformance checking    | Validation result, optionally persisted |
| Inspection                | Scientific artifact examination  | Inspection result, optionally persisted |

The common foundation is artifact management and explicit contracts, not a requirement that all operations execute through one universal method signature.

## 3. Scientific artifact categories

`ResourceArtifact`, `SubstrateArtifact`, and `TaskCorpusArtifact` are only the initial categories.

The architecture needs an extensible artifact vocabulary that supports the entire research lifecycle without requiring changes to the generic framework whenever a new scientific output appears.

### 3.1 UML artifact taxonomy

\#chatgpt-mermaid-\_r_ph\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_ph\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_ph\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_ph\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_ph\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ph\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_ph\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_ph\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_ph\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_ph\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_ph\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_ph\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_ph\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_ph\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_ph\_ p{margin:0;}#chatgpt-mermaid-\_r_ph\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_ph\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_ph\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ph\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ph\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_ph\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_ph\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ph\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ph\_ .nodeLabel,#chatgpt-mermaid-\_r_ph\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ph\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_ph\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ph\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ph\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ph\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ph\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ph\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_ph\_ .node rect,#chatgpt-mermaid-\_r_ph\_ .node circle,#chatgpt-mermaid-\_r_ph\_ .node ellipse,#chatgpt-mermaid-\_r_ph\_ .node polygon,#chatgpt-mermaid-\_r_ph\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_ph\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_ph\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_ph\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_ph\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_ph\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_ph\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_ph\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_ph\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_ph\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_ph\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_ph\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_ph\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_ph\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_ph\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_ph\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_ph\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_ph\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ph\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_ph\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ph\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_ph\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_ph\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_ph\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_ph\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_ph\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_ph\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_ph\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_ph\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_ph\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ph\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_ph\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ph\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«conceptual»ScientificArtifactidentityartifactKindcontentContractprovenancelogicalResources«artifact kind»ResourceArtifact«artifact kind»SubstrateArtifact«artifact kind»TaskCorpusArtifact«artifact kind»ModelArtifact«artifact kind»TrainingArtifact«artifact kind»PredictionArtifact«artifact kind»EvaluationArtifact«artifact kind»AnalysisArtifact«artifact kind»ReportArtifact

UML conceptual taxonomy. Generalization denotes shared artifact semantics, not a mandatory Python inheritance hierarchy.

All artifact categories share management-level properties. Their scientific content may be completely different.

A graph dataset can contain thousands of individual records. A model artifact can contain tensors and architecture descriptors. An evaluation artifact can contain metric aggregates and individual predictions. A report artifact can contain rendered figures and a scientific narrative.

None of these requires identical physical storage or identical in-memory objects.

### 3.2 Artifact category semantics

| Kind        | Scientific role                            | Typical content                                                 |
| ----------- | ------------------------------------------ | --------------------------------------------------------------- |
| Resource    | Captured external scientific material      | Generator outputs, downloaded datasets, authoritative snapshots |
| Substrate   | Reusable task-neutral scientific structure | Graphs, topologies, observation fields                          |
| Task corpus | Scientific problems and targets            | Cases, queries, episodes, trajectories, partitions              |
| Model       | Model definition or state                  | Parameters, architecture descriptors, model metadata            |
| Training    | Evidence from a training execution         | Optimizer state, training history, checkpoints, logs            |
| Prediction  | Model-produced outputs                     | Inferences, generated trajectories, predictions                 |
| Evaluation  | Measured performance                       | Metrics, individual results, evaluation configurations          |
| Analysis    | Derived scientific interpretation          | Statistical results, comparisons, diagnostics                   |
| Report      | Published or assembled scientific output   | Tables, figures, documents, summaries                           |

These are proposed categories, not an exhaustive enumeration.

A future scientific operation may produce a new artifact kind without changing the underlying artifact management concepts.

For example, a representation-analysis experiment might produce a `RepresentationArtifact`, and a hyperparameter search might produce a `SearchStudyArtifact`.

The generic framework should be concerned with whether these artifacts have valid identity, content descriptors, integrity, and provenance, rather than requiring a predefined exhaustive scientific taxonomy.

### 3.3 Artifact kind is not scientific content

The fundamental distinction is:

\\[ \text{Artifact kind} \neq \text{Content contract} \\]

An artifact kind describes the artifact's role.

A content contract describes how its content is interpreted.

A scientific specification defines the rules governing its production and validation.

For example:

| Dimension                  | Dagflow             | Dungeon                       | Trained HRM                           |
| -------------------------- | ------------------- | ----------------------------- | ------------------------------------- |
| Artifact kind              | Substrate           | Substrate                     | Model                                 |
| Scientific definition      | `dagflow/v1`        | Proposed `dungeon/v1`         | HRM model/training specifications     |
| Content contract           | `simple-digraph/v1` | `raster-topology/v1`          | Versioned model-state contract        |
| Primary content            | Directed graphs     | Traversable raster topologies | Parameters and associated model state |
| Upstream artifact required | No                  | DungeonGen resource           | Typically a task corpus for training  |

The exact Dungeon and model specifications remain to be defined under the revised architecture.

A scientific artifact can contain several logical resources, each with a different content schema. Therefore, one artifact-level content contract reference may describe the primary payload without completely describing every constituent resource.

## 4. The corrected scientific production graph

The changes to DungeonGen and Maze-ND establish an important separation between external scientific software and EHP-SN's own scientific definitions.

### 4.1 Resource, substrate, and task relationships

\#chatgpt-mermaid-\_r_pq\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_pq\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_pq\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_pq\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_pq\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_pq\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_pq\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_pq\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_pq\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_pq\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_pq\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_pq\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_pq\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_pq\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_pq\_ p{margin:0;}#chatgpt-mermaid-\_r_pq\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_pq\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_pq\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_pq\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_pq\_ .label text,#chatgpt-mermaid-\_r_pq\_ span{fill:rgb(237, 237, 237);color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_pq\_ .node rect,#chatgpt-mermaid-\_r_pq\_ .node circle,#chatgpt-mermaid-\_r_pq\_ .node ellipse,#chatgpt-mermaid-\_r_pq\_ .node polygon,#chatgpt-mermaid-\_r_pq\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_pq\_ .rough-node .label text,#chatgpt-mermaid-\_r_pq\_ .node .label text,#chatgpt-mermaid-\_r_pq\_ .image-shape .label,#chatgpt-mermaid-\_r_pq\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_pq\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_pq\_ .rough-node .label,#chatgpt-mermaid-\_r_pq\_ .node .label,#chatgpt-mermaid-\_r_pq\_ .image-shape .label,#chatgpt-mermaid-\_r_pq\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_pq\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_pq\_ .root .anchor path{fill:rgb(175, 175, 175)!important;stroke-width:0;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_pq\_ .arrowheadPath{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_pq\_ .edgePath .path{stroke:rgb(175, 175, 175);stroke-width:1px;}#chatgpt-mermaid-\_r_pq\_ .flowchart-link{stroke:rgb(175, 175, 175);fill:none;}#chatgpt-mermaid-\_r_pq\_ .edgeLabel{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_pq\_ .edgeLabel p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_pq\_ .edgeLabel rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_pq\_ .labelBkg{background-color:rgba(0, 0, 0, 0.5);}#chatgpt-mermaid-\_r_pq\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_pq\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_pq\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_pq\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(48, 48, 48);border:1px solid rgba(255, 255, 255, 0.15);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_pq\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_pq\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_pq\_ .icon-shape,#chatgpt-mermaid-\_r_pq\_ .image-shape{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_pq\_ .icon-shape p,#chatgpt-mermaid-\_r_pq\_ .image-shape p{background-color:rgb(0, 0, 0);padding:2px;}#chatgpt-mermaid-\_r_pq\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_pq\_ .image-shape .label rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_pq\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_pq\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_pq\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_pq\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_pq\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_pq\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_pq\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_pq\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_pq\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_pq\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-\_r_pq\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-\_r_pq\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_pq\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_pq\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-\_r_pq\_ .node rect,#chatgpt-mermaid-\_r_pq\_ .node circle,#chatgpt-mermaid-\_r_pq\_ .node ellipse,#chatgpt-mermaid-\_r_pq\_ .node polygon,#chatgpt-mermaid-\_r_pq\_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_pq\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_pq\_ .node.mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_pq\_ .edgePaths .flowchart-link{stroke:rgb(175, 175, 175);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_pq\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_pq\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}Task corpus productionSubstrate artifact productionResource artifact productionExternal scientific dependenciesArena corpusMazeHard corpusDungeon topologyDagflow graphsObsField observationsDungeonGen resourceMaze-ND resourceFlaitenberger resourceDungeonGen libraryMaze-ND libraryFlaitenberger repository

Scientific production graph. Dagflow and ObsField are independent generators; Maze-ND has no assumed downstream consumer. Connections denote material dependencies, not code imports.

### 4.2 Scientific operation ownership

| Scientific definition     | External dependency                                    | Artifact inputs                                | Output kind |
| ------------------------- | ------------------------------------------------------ | ---------------------------------------------- | ----------- |
| DungeonGen integration    | DungeonGen library                                     | None required                                  | Resource    |
| Maze-ND integration       | Maze-ND library                                        | None required                                  | Resource    |
| Flaitenberger acquisition | External repository                                    | None required                                  | Resource    |
| Dagflow                   | NetworkX as generation dependency                      | None required                                  | Substrate   |
| ObsField                  | Assignment implementation                              | None required                                  | Substrate   |
| Dungeon                   | Uses already captured DungeonGen content               | DungeonGen resource                            | Substrate   |
| Arena                     | No particular producer required                        | Compatible topology and observation substrates | Task corpus |
| MazeHard                  | No direct repository access required after acquisition | Flaitenberger resource                         | Task corpus |

The last three examples demonstrate why scientific artifact compatibility must be established through contracts rather than through dependency on the original producer.

### 4.3 DungeonGen and Dungeon

DungeonGen is now an external dependency integrated through a resource-producing operation.

Dungeon is a separate scientific definition.

The boundary is:

Dungeon definitionArtifact managementExternal DungeonGenDungeonGen integrationDungeon definitionArtifact managementExternal DungeonGenDungeonGen integration#chatgpt-mermaid-\_r_q3\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_q3\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_q3\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_q3\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_q3\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_q3\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_q3\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_q3\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_q3\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_q3\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_q3\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_q3\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_q3\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_q3\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_q3\_ p{margin:0;}#chatgpt-mermaid-\_r_q3\_ .actor{stroke:rgb(31, 78, 148);fill:rgb(9, 23, 44);stroke-width:1;}#chatgpt-mermaid-\_r_q3\_ rect.actor.outer-path[data-look="neo"]{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_q3\_ rect.note[data-look="neo"]{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_q3\_ text.actor>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_q3\_ .actor-line{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_q3\_ .innerArc{stroke-width:1.5;stroke-dasharray:none;}#chatgpt-mermaid-\_r_q3\_ .messageLine0{stroke-width:1.5;stroke-dasharray:none;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_q3\_ .messageLine1{stroke-width:1.5;stroke-dasharray:2,2;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_q3\_ [id$="-arrowhead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_q3\_ .sequenceNumber{fill:#505050;}#chatgpt-mermaid-\_r_q3\_ [id$="-sequencenumber"]{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_q3\_ [id$="-crosshead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_q3\_ .messageText{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_q3\_ .labelBox{stroke:rgba(255, 255, 255, 0.15);fill:rgb(0, 0, 0);filter:none;}#chatgpt-mermaid-\_r_q3\_ .labelText,#chatgpt-mermaid-\_r_q3\_ .labelText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_q3\_ .loopText,#chatgpt-mermaid-\_r_q3\_ .loopText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_q3\_ .sectionTitle,#chatgpt-mermaid-\_r_q3\_ .sectionTitle>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_q3\_ .loopLine{stroke-width:2px;stroke-dasharray:2,2;stroke:rgba(255, 255, 255, 0.15);fill:rgba(255, 255, 255, 0.15);}#chatgpt-mermaid-\_r_q3\_ .note{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_q3\_ .noteText,#chatgpt-mermaid-\_r_q3\_ .noteText>tspan{fill:rgb(237, 237, 237);stroke:none;font-weight:normal;}#chatgpt-mermaid-\_r_q3\_ .activation0{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_q3\_ .activation1{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_q3\_ .activation2{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_q3\_ .actorPopupMenu{position:absolute;}#chatgpt-mermaid-\_r_q3\_ .actorPopupMenuPanel{position:absolute;fill:rgb(9, 23, 44);box-shadow:0px 8px 16px 0px rgba(0,0,0,0.2);filter:drop-shadow(3px 5px 2px rgb(0 0 0 / 0.4));}#chatgpt-mermaid-\_r_q3\_ .actor-man circle,#chatgpt-mermaid-\_r_q3\_ line{fill:rgb(9, 23, 44);stroke-width:2px;}#chatgpt-mermaid-\_r_q3\_ g rect.rect{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_q3\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_q3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_q3\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_q3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_q3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_q3\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_q3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_q3\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}ResearcherRequest resource generationGenerate external materialSource representationPublish resource with source evidenceDungeonGen resource referenceTransform resourceResolve resource artifactVerified source materialInterpret and normalize topologyValidate scientific invariantsPublish raster-topology substrateDungeon substrate referenceResearcher

The legacy DungeonGen specification combines external generation, conversion, acceptance, topology normalization, deduplication, and publication under one substrate definition. These responsibilities need to be redistributed.

The updated design allocates external source production to DungeonGen integration and topology semantics to Dungeon.

The DungeonGen resource content contract needs to preserve the material Dungeon requires to perform conversion reliably. This might be generator-native geometry or a stable intermediate representation. It should not be assumed to be `raster-topology/v1`.

The Dungeon substrate contract guarantees that its resulting records conform to `raster-topology/v1` and any stronger Dungeon-specific scientific invariants.

Dungeon does not independently choose or invoke an arbitrary external generator during transformation. Its authoritative scientific input is the declared resource artifact.

### 4.4 Maze-ND

Maze-ND is not an EHP-SN substrate.

It is an external library integrated through the resource layer.

Its integration produces a managed resource artifact that preserves the relevant external outputs, source identity, generation configuration, and provenance.

No general-purpose Maze-ND substrate or mandatory normalization stage is introduced.

The legacy Maze-ND document defines extraction of source topology, removal of start/goal overlays, preservation of orientation, deduplication, and source-row lineage. These are meaningful rules from the previous architecture, but they are not automatically the semantics of the new resource definition.

The new resource contract must describe what the external Maze-ND software actually produces.

Any later conversion into a shared scientific content contract must be justified by an actual consumer.

### 4.5 Flaitenberger and MazeHard

Flaitenberger represents an authoritative external data source.

Its acquisition operation produces a managed resource artifact, including the original source material necessary to reproduce MazeHard.

MazeHard consumes that resource and constructs scientific task cases.

MazeHard definitionArtifact managementExternal repositoryFlaitenberger integrationMazeHard definitionArtifact managementExternal repositoryFlaitenberger integration#chatgpt-mermaid-\_r_qc\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_qc\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_qc\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_qc\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_qc\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_qc\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_qc\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_qc\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_qc\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_qc\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_qc\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_qc\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_qc\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_qc\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_qc\_ p{margin:0;}#chatgpt-mermaid-\_r_qc\_ .actor{stroke:rgb(31, 78, 148);fill:rgb(9, 23, 44);stroke-width:1;}#chatgpt-mermaid-\_r_qc\_ rect.actor.outer-path[data-look="neo"]{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_qc\_ rect.note[data-look="neo"]{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_qc\_ text.actor>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_qc\_ .actor-line{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_qc\_ .innerArc{stroke-width:1.5;stroke-dasharray:none;}#chatgpt-mermaid-\_r_qc\_ .messageLine0{stroke-width:1.5;stroke-dasharray:none;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_qc\_ .messageLine1{stroke-width:1.5;stroke-dasharray:2,2;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_qc\_ [id$="-arrowhead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_qc\_ .sequenceNumber{fill:#505050;}#chatgpt-mermaid-\_r_qc\_ [id$="-sequencenumber"]{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_qc\_ [id$="-crosshead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_qc\_ .messageText{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_qc\_ .labelBox{stroke:rgba(255, 255, 255, 0.15);fill:rgb(0, 0, 0);filter:none;}#chatgpt-mermaid-\_r_qc\_ .labelText,#chatgpt-mermaid-\_r_qc\_ .labelText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_qc\_ .loopText,#chatgpt-mermaid-\_r_qc\_ .loopText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_qc\_ .sectionTitle,#chatgpt-mermaid-\_r_qc\_ .sectionTitle>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_qc\_ .loopLine{stroke-width:2px;stroke-dasharray:2,2;stroke:rgba(255, 255, 255, 0.15);fill:rgba(255, 255, 255, 0.15);}#chatgpt-mermaid-\_r_qc\_ .note{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_qc\_ .noteText,#chatgpt-mermaid-\_r_qc\_ .noteText>tspan{fill:rgb(237, 237, 237);stroke:none;font-weight:normal;}#chatgpt-mermaid-\_r_qc\_ .activation0{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_qc\_ .activation1{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_qc\_ .activation2{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_qc\_ .actorPopupMenu{position:absolute;}#chatgpt-mermaid-\_r_qc\_ .actorPopupMenuPanel{position:absolute;fill:rgb(9, 23, 44);box-shadow:0px 8px 16px 0px rgba(0,0,0,0.2);filter:drop-shadow(3px 5px 2px rgb(0 0 0 / 0.4));}#chatgpt-mermaid-\_r_qc\_ .actor-man circle,#chatgpt-mermaid-\_r_qc\_ line{fill:rgb(9, 23, 44);stroke-width:2px;}#chatgpt-mermaid-\_r_qc\_ g rect.rect{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_qc\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_qc\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_qc\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_qc\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_qc\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_qc\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_qc\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_qc\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}ResearcherAcquire source snapshotResolve exact source revisionDataset and source metadataPublish verified resourceResource referenceConstruct MazeHard corpusResolve resource referenceSource problems and metadataInterpret task semanticsConstruct cases and partitionsPublish task corpusTask corpus referenceResearcher

The resource preserves source-provided information. MazeHard determines how that information becomes an EHP-SN task corpus.

Source starts, goals, solutions, and partitions remain available without necessarily becoming independently managed substrate artifacts.

## 5. Scientific contracts

Contracts are the most important interoperability mechanism in this architecture.

However, contract should not be treated as one undifferentiated concept.

The scientific system needs several different contractual dimensions, each answering a distinct question.

### 5.1 Contract classification

| Contract                  | Primary question                                                    | Responsible scope                              |
| ------------------------- | ------------------------------------------------------------------- | ---------------------------------------------- |
| Artifact management       | Can this output be identified, resolved, verified, and traced?      | `ehp_sn`                                       |
| Content                   | What does the stored scientific material mean?                      | Shared schema specification and its owner      |
| Scientific definition     | What scientific behavior and invariants are guaranteed?             | `ehp_research`                                 |
| Operation I/O             | Which inputs are required and what outputs are produced?            | Framework boundary and scientific definition   |
| Capability                | Which additional properties does this content guarantee?            | Contract specification and scientific producer |
| Compatibility             | Can these particular inputs be used together for this operation?    | Consuming scientific definition                |
| Execution/reproducibility | What was executed, using which effective inputs and implementation? | Framework mechanics and producer evidence      |

This classification does not require seven classes or seven independent framework modules.

It establishes distinct responsibilities that must not be confused.

### 5.2 UML contract relationship model

\#chatgpt-mermaid-\_r_ql\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_ql\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_ql\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_ql\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_ql\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ql\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_ql\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_ql\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_ql\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_ql\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_ql\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_ql\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_ql\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_ql\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_ql\_ p{margin:0;}#chatgpt-mermaid-\_r_ql\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_ql\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_ql\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ql\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ql\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_ql\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_ql\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ql\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ql\_ .nodeLabel,#chatgpt-mermaid-\_r_ql\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ql\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_ql\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ql\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ql\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ql\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ql\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ql\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_ql\_ .node rect,#chatgpt-mermaid-\_r_ql\_ .node circle,#chatgpt-mermaid-\_r_ql\_ .node ellipse,#chatgpt-mermaid-\_r_ql\_ .node polygon,#chatgpt-mermaid-\_r_ql\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_ql\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_ql\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_ql\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_ql\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_ql\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_ql\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_ql\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_ql\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_ql\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_ql\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_ql\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_ql\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_ql\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_ql\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_ql\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_ql\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_ql\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ql\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_ql\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ql\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_ql\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_ql\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_ql\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_ql\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_ql\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_ql\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_ql\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_ql\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_ql\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ql\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_ql\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ql\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«scientific contract»ScientificDefinitionspecificationReferencescientificInvariants«operation contract»OperationDeclarationrequiredInputRolesdeclaredOutputsfailureSemantics«management contract»ArtifactDescriptorartifactIdentityartifactKindintegrity«content specification»ContentContractschemaReferencerepresentationSemanticsconformanceRules«scientific property»Capabilitynamevalueevidence«managed result»ScientificArtifact«consuming requirement»InputRequirementinputRolerequiredContentrequiredPropertiesdeclaresrequiresdescribed bycontent conforms toexhibitsexpectsconstrains111110..\*0..\*11..\*0..\*

UML conceptual class diagram. Contract references, multiplicities, and relationships express domain responsibilities, not final Python declarations. In particular, conformance must be established by validation rather than inferred solely from a declared reference.

### 5.3 Content contracts

A content contract describes reusable scientific meaning independently of how the material was produced.

Examples include:

| Content contract              | Meaning                                                                       |
| ----------------------------- | ----------------------------------------------------------------------------- |
| `simple-digraph/v1`           | Directed graph structure and canonical graph-record semantics                 |
| `raster-topology/v1`          | Raster passability, state enumeration, and movement semantics                 |
| `categorical-field/v1`        | Categorical observations defined over an ambient domain                       |
| DungeonGen resource contract  | External DungeonGen output interpreted under a declared stable representation |
| Flaitenberger source contract | Source problem records and their authoritative field semantics                |
| Model-state contract          | Model architecture/state interpretation and parameter compatibility           |
| Prediction contract           | Model-generated outputs and their association with inputs                     |
| Evaluation-result contract    | Metrics, observations, aggregations, and evaluation evidence                  |

The first three already appear in the legacy scientific specifications. The others illustrate contracts that need to be developed or revised.

The shared content contract defines the scientific interface a downstream consumer can rely upon.

For example, Arena should not require Dungeon-specific record classes if it only needs valid raster-topology information.

### 5.4 Producer contracts

Producer contracts define scientific guarantees beyond the shared content contract.

For Dagflow, the `single-terminal` variant guarantees a directed acyclic graph with exactly one terminal and reachability of that terminal from every node.

The common graph schema describes graph representation. Dagflow supplies stronger guarantees about the generated graph family.

For Dungeon, the definition might enforce a connected raster topology under a declared normalization and acceptance policy.

For ObsField, the scientific specification determines observation assignment protocols and guarantees about coverage and persistence.

These guarantees belong to the producer's scientific behavior, not necessarily to every artifact using the same shared content schema.

### 5.5 Capability contracts

Capabilities describe scientifically meaningful properties that may differ between conforming artifacts.

A raster-topology schema may permit both connected and disconnected maps.

One artifact could provide:

```
schema: raster-topology/v1
connected: true
component_count: 1
```

Another could provide:

```
schema: raster-topology/v1
connected: false
component_count: 3
```

Both may conform to the shared schema.

A task requiring connected topology accepts the former and rejects the latter as an incompatible input.

The latter is not scientifically invalid merely because it cannot satisfy that task.

Capabilities can exist at different granularities. For example, an artifact containing many graph or topology records might have per-record connectedness properties, while its artifact-level descriptor provides a guarantee that all records satisfy a condition.

These two meanings should not be conflated.

### 5.6 Compatibility contracts

Compatibility is a relation between a consuming operation's requirements and the properties of particular inputs.

A consumer may require one specific content contract, several capabilities, and compatibility between multiple inputs.

For Arena, two individually valid artifacts may still be mutually incompatible.

A topology and observation field could have different coordinate domains, incompatible positional mappings, or mismatched vocabulary assumptions.

Arena owns those composition rules.

\#chatgpt-mermaid-\_r_ra\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_ra\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_ra\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_ra\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_ra\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ra\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_ra\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_ra\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_ra\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_ra\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_ra\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_ra\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_ra\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_ra\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_ra\_ p{margin:0;}#chatgpt-mermaid-\_r_ra\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_ra\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_ra\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ra\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ra\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_ra\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_ra\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ra\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ra\_ .nodeLabel,#chatgpt-mermaid-\_r_ra\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ra\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_ra\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ra\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ra\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ra\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ra\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_ra\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_ra\_ .node rect,#chatgpt-mermaid-\_r_ra\_ .node circle,#chatgpt-mermaid-\_r_ra\_ .node ellipse,#chatgpt-mermaid-\_r_ra\_ .node polygon,#chatgpt-mermaid-\_r_ra\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_ra\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_ra\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_ra\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_ra\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_ra\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_ra\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_ra\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_ra\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_ra\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_ra\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_ra\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_ra\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_ra\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_ra\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_ra\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_ra\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_ra\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_ra\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_ra\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_ra\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_ra\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_ra\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_ra\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_ra\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_ra\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_ra\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_ra\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_ra\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_ra\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ra\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_ra\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_ra\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«input content»RasterTopologypassabilitystateDomainmovementSemantics«input content»CategoricalFieldambientDomainvocabularyobservationAssignment«scientific consumer»ArenaDefinitiontopologyRequirementsobservationRequirementscompositionRules«output artifact»ArenaCorpustaskCasestaskPartitionsinputLineagerequiresmay requireproduces

UML class relationship view of scientific composition. An observation field is required for variants that define observable navigation, but the architecture does not require every hypothetical Arena variant to use one.

### 5.7 Validation is not identical to compatibility

A useful separation is:

| Check                     | Question                                            | Example failure                                       |
| ------------------------- | --------------------------------------------------- | ----------------------------------------------------- |
| Integrity                 | Is the artifact complete and uncorrupted?           | Missing payload or digest mismatch                    |
| Content conformance       | Does the payload obey its schema?                   | Invalid edge endpoint                                 |
| Producer conformance      | Does it satisfy the declared scientific definition? | Dagflow graph contains a cycle                        |
| Input compatibility       | Does this consumer accept the artifact?             | Arena requires connected topology                     |
| Cross-input compatibility | Can the selected inputs be composed?                | Observation field has an incompatible spatial mapping |

These checks should produce distinguishable diagnostics.

An artifact that fails integrity checks is different from one that is scientifically valid but inappropriate for a particular experiment.

The common framework coordinates generic checks. The scientific library supplies the domain-specific validation logic.

## 6. Artifact identity and provenance

The design must distinguish the identity of a scientific definition, a request, a materialized result, and an execution.

These are related concepts but not interchangeable.

### 6.1 Identity dimensions

| Identity               | Represents                                                             | Example                                                       |
| ---------------------- | ---------------------------------------------------------------------- | ------------------------------------------------------------- |
| Definition identity    | Versioned scientific rules                                             | `dagflow/v1`                                                  |
| Configuration identity | Effective semantic parameters                                          | Seed, graph size, generation protocol                         |
| Input identity         | Exact artifact dependencies and their semantic roles                   | Topology artifact used by Arena                               |
| Build-request identity | Resolved scientific request                                            | Dagflow definition + effective parameters + requested records |
| Artifact identity      | Persistent managed output                                              | Published graph collection                                    |
| Content digest         | Materialized content integrity/equality under a defined hashing policy | Digest of an immutable payload                                |
| Execution identity     | Concrete execution attempt                                             | A particular training or generation run                       |

The fact that two executions have the same request identity does not guarantee identical materialized results.

For deterministic generation, reproducibility may be a normative requirement.

For training on nondeterministic hardware, exact binary reproducibility may not be guaranteed even with the same inputs.

Consequently, artifact identity should not be defined exclusively as a hash of the requested configuration unless the framework explicitly accounts for the associated uniqueness and determinism requirements.

Request equivalence and content equivalence are different relations.

### 6.2 UML provenance model

\#chatgpt-mermaid-\_r_rj\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_rj\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_rj\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_rj\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_rj\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rj\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_rj\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_rj\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_rj\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_rj\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_rj\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_rj\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_rj\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_rj\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_rj\_ p{margin:0;}#chatgpt-mermaid-\_r_rj\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_rj\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_rj\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rj\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rj\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_rj\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_rj\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rj\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rj\_ .nodeLabel,#chatgpt-mermaid-\_r_rj\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rj\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_rj\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rj\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_rj\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rj\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_rj\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_rj\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_rj\_ .node rect,#chatgpt-mermaid-\_r_rj\_ .node circle,#chatgpt-mermaid-\_r_rj\_ .node ellipse,#chatgpt-mermaid-\_r_rj\_ .node polygon,#chatgpt-mermaid-\_r_rj\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_rj\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_rj\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_rj\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_rj\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_rj\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_rj\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_rj\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_rj\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_rj\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_rj\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_rj\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_rj\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_rj\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_rj\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_rj\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_rj\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_rj\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_rj\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_rj\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rj\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_rj\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_rj\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_rj\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_rj\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_rj\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_rj\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_rj\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_rj\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_rj\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rj\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_rj\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rj\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}ScientificArtifactartifactIdentityartifactKindcontentDigestExecutionRecordexecutionIdentitystatusstartTimecompletionTimeOperationRequestdefinitionReferenceeffectiveConfigurationrequestIdentityArtifactInputsemanticRoleartifactReferenceArtifactOutputoutputRoleartifactReferenceSoftwareEvidencepackageVersionssourceRevisionsexecutionEnvironmentexecutesconsumesproducesrecordsreferencesreferences1111\*\*10..\*0..\*0..111

UML conceptual provenance model. Multiple execution attempts may reference the same artifact; execution identity and artifact identity remain independent.

### 6.3 Provenance roles

A provenance link must describe why an artifact was consumed.

For example, Arena may depend on a topology substrate and an observation-field substrate. Both are substrate artifacts, but they serve different scientific purposes.

Similarly, model evaluation might depend on two checkpoints representing a candidate and a baseline. Their kinds and schemas can be identical while their roles remain distinct.

Input roles therefore carry scientific meaning and must be preserved.

### 6.4 Materialized content and source identity

A managed external resource must preserve sufficient information to identify the source that produced it.

For an acquired repository snapshot, a mutable repository URL is not sufficient. A precise revision or snapshot and verifiable content evidence are required.

For procedurally generated resources, dependency versions, generator parameters, randomness policy, and relevant source revisions become part of reproducibility evidence.

A resource can remain usable even when the original source is temporarily unavailable, provided its own artifact contains all required material.

This is especially important for MazeHard consuming previously acquired Flaitenberger data.

## 7. Artifact lifecycle

Artifact persistence has different semantics from scientific execution.

An artifact should only be exposed as a published, valid managed result when its publication requirements have been satisfied.

At the same time, an unsuccessful generation attempt may contain valuable diagnostic evidence.

These two concerns should be represented separately.

### 7.1 UML state machine — managed artifact publication

\#chatgpt-mermaid-\_r_rs\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_rs\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_rs\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_rs\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_rs\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rs\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_rs\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_rs\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_rs\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_rs\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_rs\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_rs\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_rs\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_rs\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_rs\_ p{margin:0;}#chatgpt-mermaid-\_r_rs\_ defs [id$="-barbEnd"]{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_rs\_ g.stateGroup text{fill:rgb(31, 78, 148);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_rs\_ g.stateGroup text{fill:rgb(237, 237, 237);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_rs\_ g.stateGroup .state-title{font-weight:bolder;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rs\_ g.stateGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_rs\_ g.stateGroup line{stroke:rgb(175, 175, 175);stroke-width:1;}#chatgpt-mermaid-\_r_rs\_ .transition{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_rs\_ .stateGroup .composit{fill:transparent;border-bottom:1px;}#chatgpt-mermaid-\_r_rs\_ .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#chatgpt-mermaid-\_r_rs\_ .state-note{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_rs\_ .state-note text{fill:rgb(237, 237, 237);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_rs\_ .stateLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_rs\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_rs\_ .edgeLabel{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_rs\_ .edgeLabel p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_rs\_ .edgeLabel rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_rs\_ .edgeLabel .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rs\_ .label div .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rs\_ .stateLabel text{fill:rgb(237, 237, 237);font-size:10px;font-weight:bold;}#chatgpt-mermaid-\_r_rs\_ .node circle.state-start{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_rs\_ .node .fork-join{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_rs\_ .node circle.state-end{fill:rgb(31, 78, 148);stroke:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_rs\_ .end-state-inner{fill:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_rs\_ .node rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_rs\_ .node polygon{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_rs\_ [id$="-barbEnd"]{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_rs\_ .statediagram-cluster rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_rs\_ .cluster-label,#chatgpt-mermaid-\_r_rs\_ .nodeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rs\_ .statediagram-cluster rect.outer{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_rs\_ .statediagram-state .divider{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_rs\_ .statediagram-state .title-state{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_rs\_ .statediagram-cluster.statediagram-cluster .inner{fill:transparent;}#chatgpt-mermaid-\_r_rs\_ .statediagram-cluster.statediagram-cluster-alt .inner{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_rs\_ .statediagram-cluster .inner{rx:0;ry:0;}#chatgpt-mermaid-\_r_rs\_ .statediagram-state rect.basic{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_rs\_ .statediagram-state rect.divider{stroke-dasharray:10,10;fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_rs\_ .note-edge{stroke-dasharray:5;}#chatgpt-mermaid-\_r_rs\_ .statediagram-note rect{fill:rgb(48, 48, 48);stroke:rgb(58, 132, 63);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_rs\_ .statediagram-note rect{fill:rgb(48, 48, 48);stroke:rgb(58, 132, 63);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_rs\_ .statediagram-note text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rs\_ .statediagram-note .nodeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rs\_ .statediagram .edgeLabel{color:red;}#chatgpt-mermaid-\_r_rs\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_rs\_ [id$="-dependencyEnd"]{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);stroke-width:1;}#chatgpt-mermaid-\_r_rs\_ .statediagramTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].statediagram-cluster rect{fill:rgb(9, 23, 44);stroke:url(#chatgpt-mermaid-\_r_rs\_-gradient);stroke-width:1;}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].statediagram-cluster rect.outer{rx:5px;ry:5px;filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rs\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_rs\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_rs\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_rs\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_rs\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rs\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_rs\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_rs\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}StagingVerifyingPublishedRejectedAbandonedBegin materializationComplete payload writingRequired checks succeedRequired checks failExecution interrupted

UML state-machine model of publication. It is a proposed minimal logical lifecycle, not a mandate to implement a persistent state-machine engine.

The critical distinction is between attempted execution and published artifact.

A failed execution may preserve an execution record and diagnostic material without publishing the invalid scientific content as a usable artifact.

The exact policy for retaining rejected or incomplete material is an artifact-management decision.

### 7.2 Immutable publication

A published artifact should be treated as immutable in its scientific content and identity-bearing metadata.

If a new experiment changes the generation policy or scientific configuration, it should normally produce another artifact rather than altering the old result.

This supports reproducibility, provenance, and reliable downstream references.

### 7.3 Validation evidence

Scientific validation can be expensive. Some checks can operate on metadata, whereas others require complete record inspection.

The system should distinguish what was actually verified.

For instance, checking the presence of a `raster-topology/v1` reference does not prove that all topology records satisfy the schema.

A downstream consumer should be able to distinguish declared properties, previously verified guarantees, and properties requiring new validation.

That distinction does not necessarily require a standalone validation-artifact category. Validation results may initially be associated with artifact metadata or execution evidence.

## 8. Library-oriented application architecture

The design no longer assumes a public CLI.

The two Python packages are directly consumable libraries.

### 8.1 UML package organization

\#chatgpt-mermaid-\_r_s5\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_s5\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_s5\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_s5\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_s5\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_s5\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_s5\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_s5\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_s5\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_s5\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_s5\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_s5\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_s5\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_s5\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_s5\_ p{margin:0;}#chatgpt-mermaid-\_r_s5\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_s5\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_s5\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_s5\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_s5\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_s5\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_s5\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_s5\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_s5\_ .nodeLabel,#chatgpt-mermaid-\_r_s5\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_s5\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_s5\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_s5\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_s5\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_s5\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_s5\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_s5\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_s5\_ .node rect,#chatgpt-mermaid-\_r_s5\_ .node circle,#chatgpt-mermaid-\_r_s5\_ .node ellipse,#chatgpt-mermaid-\_r_s5\_ .node polygon,#chatgpt-mermaid-\_r_s5\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_s5\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_s5\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_s5\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_s5\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_s5\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_s5\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_s5\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_s5\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_s5\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_s5\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_s5\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_s5\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_s5\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_s5\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_s5\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_s5\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_s5\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_s5\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_s5\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_s5\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_s5\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_s5\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_s5\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_s5\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_s5\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_s5\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_s5\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_s5\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_s5\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_s5\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_s5\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_s5\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}ehp_snehp_research«public boundary»OperationsScientific operation contracts«public boundary»ArtifactsArtifact references and inspection«shared specifications»ContractsScientific content contracts«scientific definitions»ResourcesExternal integrations«scientific definitions»SubstratesScientific structure generation«scientific definitions»TasksTask corpus construction«scientific definitions»ModelsModel behavior«scientific definitions»ResearchMethodsEvaluation and analysis

UML logical package design. Names identify responsibilities, not proposed module filenames or a complete dependency matrix.

There are two different forms of integration.

Software integration connects scientific definitions to the shared framework contracts.

Scientific composition connects particular operations using artifacts.

These should not be confused.

Dungeon's scientific requirement for DungeonGen material does not imply that Dungeon must construct the DungeonGen integration or depend directly on the external generator library.

Its scientific dependency can be satisfied through a previously published resource artifact.

### 8.2 Application-facing operation structure

The consuming application should be able to select a scientific definition, provide its configuration and upstream artifact references, execute the operation, and use the resulting artifacts.

The exact public method names are not established yet.

However, the consumer-facing conceptual relationship is:

Artifact storageehp_snehp_researchResearch applicationArtifact storageehp_snehp_researchResearch application#chatgpt-mermaid-\_r_se\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_se\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_se\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_se\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_se\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_se\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_se\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_se\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_se\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_se\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_se\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_se\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_se\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_se\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_se\_ p{margin:0;}#chatgpt-mermaid-\_r_se\_ .actor{stroke:rgb(31, 78, 148);fill:rgb(9, 23, 44);stroke-width:1;}#chatgpt-mermaid-\_r_se\_ rect.actor.outer-path[data-look="neo"]{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_se\_ rect.note[data-look="neo"]{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_se\_ text.actor>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_se\_ .actor-line{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_se\_ .innerArc{stroke-width:1.5;stroke-dasharray:none;}#chatgpt-mermaid-\_r_se\_ .messageLine0{stroke-width:1.5;stroke-dasharray:none;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_se\_ .messageLine1{stroke-width:1.5;stroke-dasharray:2,2;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_se\_ [id$="-arrowhead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_se\_ .sequenceNumber{fill:#505050;}#chatgpt-mermaid-\_r_se\_ [id$="-sequencenumber"]{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_se\_ [id$="-crosshead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_se\_ .messageText{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_se\_ .labelBox{stroke:rgba(255, 255, 255, 0.15);fill:rgb(0, 0, 0);filter:none;}#chatgpt-mermaid-\_r_se\_ .labelText,#chatgpt-mermaid-\_r_se\_ .labelText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_se\_ .loopText,#chatgpt-mermaid-\_r_se\_ .loopText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_se\_ .sectionTitle,#chatgpt-mermaid-\_r_se\_ .sectionTitle>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_se\_ .loopLine{stroke-width:2px;stroke-dasharray:2,2;stroke:rgba(255, 255, 255, 0.15);fill:rgba(255, 255, 255, 0.15);}#chatgpt-mermaid-\_r_se\_ .note{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_se\_ .noteText,#chatgpt-mermaid-\_r_se\_ .noteText>tspan{fill:rgb(237, 237, 237);stroke:none;font-weight:normal;}#chatgpt-mermaid-\_r_se\_ .activation0{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_se\_ .activation1{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_se\_ .activation2{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_se\_ .actorPopupMenu{position:absolute;}#chatgpt-mermaid-\_r_se\_ .actorPopupMenuPanel{position:absolute;fill:rgb(9, 23, 44);box-shadow:0px 8px 16px 0px rgba(0,0,0,0.2);filter:drop-shadow(3px 5px 2px rgb(0 0 0 / 0.4));}#chatgpt-mermaid-\_r_se\_ .actor-man circle,#chatgpt-mermaid-\_r_se\_ line{fill:rgb(9, 23, 44);stroke-width:2px;}#chatgpt-mermaid-\_r_se\_ g rect.rect{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_se\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_se\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_se\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_se\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_se\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_se\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_se\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_se\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_se\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_se\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_se\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_se\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_se\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_se\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_se\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_se\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_se\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_se\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}ResearcherSelect scientific workflowSelect scientific definitionRequest operation with definition and inputsResolve required artifactsVerified referencesExecute scientific behaviorScientific output and evidenceVerify and publish outputPublished artifact referenceOperation resultArtifact reference and resultResearcher

UML sequence diagram. This describes logical responsibilities, not a forced central dispatcher or particular object-call hierarchy.

An application does not need to configure its own registries, persistence coordinators, dependency-resolution infrastructure, or CLI entry points merely to generate a research artifact.

Scientific definitions may be imported explicitly.

A registry is justified only if a real consumer needs discovery by identifier, dynamic selection, or installation-time extensibility.

If applications import and construct the definitions they use directly, registry infrastructure may be unnecessary.

### 8.3 Planning is optional behavior, not necessarily a universal execution phase

Some scientific operations may benefit from explicit planning.

For example, a large dataset build may need to resolve dependencies, estimate the number of records, and establish an immutable generation declaration.

Other operations may be sufficiently simple that exposing a separate plan object adds unnecessary ceremony.

Thus, planning can be a useful capability without being mandatory for every operation.

The reusable contract should be derived from the actual requirements of these workflows.

## 9. Configuration architecture

Configuration determines which scientific operation is requested, which semantic parameters apply, and which existing artifacts are consumed.

The workspace owns concrete selections. Scientific definitions own the meaning and validity of their parameters. The framework owns generic configuration-related mechanics needed for reproducible execution.

### 9.1 Configuration responsibilities

| Configuration concern              | Responsibility                                          |
| ---------------------------------- | ------------------------------------------------------- |
| Scientific definition selection    | Workspace                                               |
| Scientific parameter schema        | Scientific definition                                   |
| External software/source selection | Resource integration and workspace                      |
| Upstream artifact selection        | Consuming application                                   |
| Input-role semantics               | Consuming scientific definition                         |
| Effective configuration resolution | Shared framework mechanics with scientific validation   |
| Randomness semantics               | Scientific definition or referenced generation protocol |
| Operational execution settings     | Execution environment                                   |
| Artifact identity construction     | Framework                                               |
| Output storage settings            | Artifact management                                     |

Configuration structure should follow these responsibilities rather than trying to impose the same parameter fields on every scientific producer.

A Dagflow configuration can specify graph-generation rules.

A DungeonGen resource configuration can specify external generator parameters.

A Dungeon configuration can specify transformation rules and a required upstream resource.

A model-training configuration can specify optimization settings, task inputs, model composition, and training conditions.

They all participate in reproducible scientific execution without having identical scientific configuration schemas.

### 9.2 Conceptual configuration organization

```
config/
├── resources/
│   ├── dungeongen/
│   ├── maze-nd/
│   └── flaitenberger/
├── data/
│   ├── dagflow/
│   ├── dungeon/
│   └── obsfield/
├── tasks/
│   ├── arena/
│   └── mazehard/
├── train/
├── evaluate/
├── analyze/
└── report/
```

This represents a workspace convention.

The scientific operation is not required to know these paths, and an application using the libraries can maintain a completely different layout.

### 9.3 Intrinsic properties versus experimental choices

Not every scientific property belongs at the same architectural level.

The legacy Dagflow specification defines intrinsic train, validation, and test partitions as part of its graph-generation semantics.

ObsField explicitly has no intrinsic experimental partitions.

These are different scientific contracts, not merely differences in serialization.

The revised architecture should therefore avoid requiring all substrates to have splits. It should also avoid assuming that every occurrence of a partition is necessarily task-owned.

Instead, partition ownership must be defined by the relevant scientific specification.

For Dagflow, the existing split rules remain a scientific design decision requiring deliberate acceptance or revision.

For ObsField, task composition can determine experimental partitions independently of observation-field generation.

For Flaitenberger, source partitions can be preserved as source facts, while MazeHard determines how they are used in the constructed task corpus.

## 10. Extensibility across the research lifecycle

The shared artifact foundation must accommodate neural-network models, training results, predictions, evaluation, analysis, and reporting without redesigning artifact management.

### 10.1 End-to-end scientific dependency example

\#chatgpt-mermaid-\_r_st\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_st\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_st\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_st\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_st\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_st\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_st\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_st\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_st\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_st\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_st\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_st\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_st\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_st\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_st\_ p{margin:0;}#chatgpt-mermaid-\_r_st\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_st\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_st\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_st\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_st\_ .label text,#chatgpt-mermaid-\_r_st\_ span{fill:rgb(237, 237, 237);color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_st\_ .node rect,#chatgpt-mermaid-\_r_st\_ .node circle,#chatgpt-mermaid-\_r_st\_ .node ellipse,#chatgpt-mermaid-\_r_st\_ .node polygon,#chatgpt-mermaid-\_r_st\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_st\_ .rough-node .label text,#chatgpt-mermaid-\_r_st\_ .node .label text,#chatgpt-mermaid-\_r_st\_ .image-shape .label,#chatgpt-mermaid-\_r_st\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_st\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_st\_ .rough-node .label,#chatgpt-mermaid-\_r_st\_ .node .label,#chatgpt-mermaid-\_r_st\_ .image-shape .label,#chatgpt-mermaid-\_r_st\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_st\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_st\_ .root .anchor path{fill:rgb(175, 175, 175)!important;stroke-width:0;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_st\_ .arrowheadPath{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_st\_ .edgePath .path{stroke:rgb(175, 175, 175);stroke-width:1px;}#chatgpt-mermaid-\_r_st\_ .flowchart-link{stroke:rgb(175, 175, 175);fill:none;}#chatgpt-mermaid-\_r_st\_ .edgeLabel{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_st\_ .edgeLabel p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_st\_ .edgeLabel rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_st\_ .labelBkg{background-color:rgba(0, 0, 0, 0.5);}#chatgpt-mermaid-\_r_st\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_st\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_st\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_st\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(48, 48, 48);border:1px solid rgba(255, 255, 255, 0.15);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_st\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_st\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_st\_ .icon-shape,#chatgpt-mermaid-\_r_st\_ .image-shape{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_st\_ .icon-shape p,#chatgpt-mermaid-\_r_st\_ .image-shape p{background-color:rgb(0, 0, 0);padding:2px;}#chatgpt-mermaid-\_r_st\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_st\_ .image-shape .label rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_st\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_st\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_st\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_st\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_st\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_st\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_st\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_st\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_st\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_st\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_st\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_st\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_st\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_st\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_st\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_st\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_st\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_st\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_st\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_st\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-\_r_st\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-\_r_st\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_st\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_st\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-\_r_st\_ .node rect,#chatgpt-mermaid-\_r_st\_ .node circle,#chatgpt-mermaid-\_r_st\_ .node ellipse,#chatgpt-mermaid-\_r_st\_ .node polygon,#chatgpt-mermaid-\_r_st\_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_st\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_st\_ .node.mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_st\_ .edgePaths .flowchart-link{stroke:rgb(175, 175, 175);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_st\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_st\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}DungeonGen resourceDungeon substrateObsField substrateArena task corpusModel training operationModel artifactTraining historyEvaluation operationEvaluation artifactAnalysis operationAnalysis artifactReporting operationReport artifact

Illustrative artifact dependency graph spanning resource acquisition through reporting. It establishes no fixed mandatory workflow; artifact edges express scientific dependencies.

Several properties follow.

A single trained model can be evaluated against multiple task corpora.

Multiple models can be compared against the same evaluation protocol.

One analysis can consume several independent evaluation artifacts.

A report can combine evaluation results, scientific analysis, figures, and provenance from different experiments.

Training can generate several checkpoints while maintaining a common training execution history.

None of these relationships requires introducing a new generic orchestration layer for each research stage.

### 10.2 Model artifacts

A model artifact represents persistent model material.

Its scientific contract must establish how the model can be reconstructed or interpreted, including relevant model-definition identity and state compatibility.

The distinction between a model definition and a trained model artifact is important.

TEM and HRM belong to scientific model definitions.

Concrete trained parameter states belong to artifacts.

A training operation uses a model definition and configured scientific inputs, then produces one or more artifacts recording its outputs.

### 10.3 Evaluation artifacts

Evaluation results must be associated with the model, task corpus, evaluation protocol, and required model/task interface assumptions.

A numeric accuracy value alone is insufficient as a reproducible evaluation artifact.

The output may contain aggregate metrics, case-level predictions, targets, masks, and diagnostics, depending on the scientific contract.

The framework can manage the artifact without knowing what a navigation success metric or trajectory prediction means.

### 10.4 Analysis artifacts

An analysis artifact represents derived scientific evidence.

Examples include statistical comparisons, generalization studies, error distributions, embedding diagnostics, and structural analyses.

An analysis may consume evaluation artifacts, model artifacts, task corpora, or other analysis results.

It is not inherently downstream of evaluation.

### 10.5 Report artifacts

A report artifact represents an assembled scientific output.

Its content may include tables, figures, rendered documents, and the references necessary to trace presented claims to their scientific sources.

A report is therefore another managed artifact, not a special final stage that must always execute.

## 11. Consolidated UML domain model

The following diagram represents the principal conceptual entities and relationships of the proposed system.

\#chatgpt-mermaid-\_r_t6\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_t6\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_t6\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_t6\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_t6\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_t6\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_t6\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_t6\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_t6\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_t6\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_t6\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_t6\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_t6\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_t6\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_t6\_ p{margin:0;}#chatgpt-mermaid-\_r_t6\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_t6\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_t6\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_t6\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_t6\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_t6\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_t6\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_t6\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_t6\_ .nodeLabel,#chatgpt-mermaid-\_r_t6\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_t6\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_t6\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_t6\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_t6\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_t6\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_t6\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_t6\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_t6\_ .node rect,#chatgpt-mermaid-\_r_t6\_ .node circle,#chatgpt-mermaid-\_r_t6\_ .node ellipse,#chatgpt-mermaid-\_r_t6\_ .node polygon,#chatgpt-mermaid-\_r_t6\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_t6\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_t6\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_t6\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_t6\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_t6\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_t6\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_t6\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_t6\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_t6\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_t6\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_t6\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_t6\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_t6\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_t6\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_t6\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_t6\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_t6\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_t6\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_t6\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_t6\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_t6\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_t6\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_t6\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_t6\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_t6\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_t6\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_t6\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_t6\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_t6\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_t6\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_t6\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_t6\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«scientific specification»ScientificDefinitionidentitybehaviorinvariants«operation»ScientificOperationconfigurationrequiredInputsdeclaredOutputs«execution»OperationExecutionidentitystatusevidence«artifact»ScientificArtifactidentitykindintegrity«artifact content»LogicalResourceresourceRolecontentReference«scientific schema»ContentContractschemaReferencesemanticsinvariants«provenance»InputBindingsemanticRoleartifactReference«provenance»OutputBindingoutputRoleartifactReference«scientific guarantee»Capabilitypropertyvaluedefinesexecuted asconsumesproducesreferencesreferencescontainsconforms toguarantees1111\*\*1\*10..\*0..\*0..\*0..\*111..\*10..\*

UML conceptual domain model. This is the reference vocabulary for architectural calibration, not a framework implementation class diagram.

The model establishes the following relationships.

A scientific definition specifies reusable scientific behavior.

An operation applies that behavior under a configuration and declared requirements.

An execution represents a particular attempt to perform the operation.

Input bindings identify the exact upstream artifacts consumed and their scientific roles.

Output bindings associate materialized artifacts with the execution.

An artifact contains managed logical resources with explicit content contracts.

Capabilities represent additional validated scientific guarantees.

Artifact identity and execution identity remain separate.

A future artifact type does not require a new execution or persistence model.

## 12. Interpretation of the four existing scientific specifications

The uploaded specifications belong to the former architectural model and have different migration implications.

| Specification      | Corrected role                                                              | Existing semantics to retain or reconsider                                                                    |
| ------------------ | --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `dagflow-v1.md`    | Substrate definition                                                        | Directed graph structure, single-terminal guarantee, generation protocol, record identity, split rules        |
| `dungeongen-v1.md` | Split into DungeonGen resource integration and Dungeon substrate definition | Separate external generation from topology interpretation, normalization, and acceptance                      |
| `maze-nd-v1.md`    | Resource integration                                                        | Retain relevant source provenance; reconsider normalization, topology extraction, and deduplication ownership |
| `obsfield-v1.md`   | Substrate definition                                                        | Independent ambient-domain observations, assignment protocols, vocabulary, no topology dependency             |

### Dagflow

Dagflow remains an independent substrate producer.

The legacy specification distinguishes its graph class from its generator protocol and defines record-level determinism independently of worker scheduling. These are meaningful scientific guarantees.&#x20;

dagflow-v1.md

### DungeonGen

The legacy specification explicitly defines raw candidates, converted candidates, and accepted normalized topology realizations.

Under the corrected architecture, these concepts no longer automatically belong to one producer. The resource integration captures external material; Dungeon determines the scientific topology transformation.&#x20;

dungeongen-v1.md

### Maze-ND

The legacy document combines external source identity, normalization, deduplication, and topology-record lineage in a substrate.

Because Maze-ND is now an external library/resource, those responsibilities must be reconsidered. The current design does not assume that its resource records are already normalized topology records.&#x20;

maze-nd-v1.md

### ObsField

ObsField remains an independent substrate producer.

Its categorical observations are defined over an ambient domain and do not require an upstream topology. A consuming task owns the relationship between observation positions and traversable states.&#x20;

obsfield-v1.md

## 13. Architectural decisions and remaining boundaries

The following describes what I understand as established direction versus provisional design.

| Statement                                                                 | Status                         |
| ------------------------------------------------------------------------- | ------------------------------ |
| `ehp_sn` and `ehp_research` are reusable Python libraries                 | Established direction          |
| Public CLI is removed from the required architecture                      | Established correction         |
| CLI-related registry infrastructure is not required                       | Established correction         |
| The fundamental model is a network of scientific operations and artifacts | Established direction          |
| Artifact kinds are extensible beyond resources, substrates, and tasks     | Established direction          |
| DungeonGen and Maze-ND are external integrations producing resources      | Established correction         |
| Dungeon produces substrates from DungeonGen resources                     | Established correction         |
| MazeHard constructs tasks from Flaitenberger resources                    | Established correction         |
| Scientific content contracts remain independent of producers              | Established direction          |
| Artifact identity and execution identity are distinct                     | Proposed foundational contract |
| Published artifact content is immutable                                   | Proposed invariant             |
| Every operation must use one universal execution interface                | Not established                |
| All artifact kinds require separate Python subclasses                     | Not required                   |
| Every operation requires explicit planning                                | Not established                |
| Every operation requires an artifact input                                | Not required                   |
| Every operation must produce an artifact                                  | Not required                   |
| Every artifact must contain scientific records                            | Not required                   |
| Every artifact must use the same physical serialization                   | Not required                   |
| Dynamic discovery or registry infrastructure is mandatory                 | Not justified                  |

The most important remaining contractual uncertainties concern the precise content of external resource artifacts, the required reproducibility guarantees for different kinds of scientific operations, and the handling of artifacts that carry several scientific content contracts.

These are boundaries to resolve from concrete scientific usage, not reasons to introduce additional framework infrastructure now.

## 14. Final architectural interpretation

The architecture I understand is:

`ehp_sn` is a generic scientific artifact and operation framework. It supplies reusable contracts and artifact-management mechanisms without embedding scientific knowledge.

`ehp_research` is the scientific library. It contains definitions that generate, transform, train, evaluate, analyze, or otherwise process scientific material.

The workspace is the consumer. It composes scientific operations using Python, configurations, and previously produced artifacts, without requiring a CLI or application-level coordination registry.

The key abstractions are scientific definitions, operations, artifacts, contracts, and provenance.

The key architectural property is that scientific interoperability is established by content contracts and consumer requirements rather than by producer identity, artifact category alone, or position in a pipeline.

Resource, substrate, task, model, training, evaluation, prediction, analysis, and report artifacts are all managed under a common foundation while preserving their distinct scientific semantics.

The appropriate next boundary for usage-first design is therefore not the CLI or a generic orchestration engine. It is the concrete library-consumer workflow connecting a scientific definition, its configuration, its required input artifacts, and the resulting persistent output.

That is the conceptual architecture I would use as the baseline for your corrections before deriving public Python APIs, tests, or framework source.
