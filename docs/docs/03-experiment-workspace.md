# EHP-SN — Experiment and Workspace Architecture

Stage 1 · Conceptual architecture · Consumer-first Python design · MLflow integration

## 1. Architectural interpretation

I understand EHP-SN as a scientific research system in which MLflow provides experiment tracking, the research workspace defines scientific investigations, `ehp_research` implements reusable scientific methods, and `ehp_sn` manages persistent scientific artifacts and their contracts.

The workspace is the application. It is not a framework-controlled directory tree, a workflow engine, or a replacement for MLflow.

The core architectural distinction is between three independently evolving things:

1. Scientific methodology: version-controlled Python source defining what the investigation does.
2. Scientific configuration: selected settings and artifact dependencies defining one experimental condition.
3. Execution evidence: an MLflow run recording which methodology and configuration were actually executed, including their resulting scientific artifacts.

These have different lifecycles. Modifying a configuration does not retroactively modify a run. Publishing a scientific artifact does not automatically create an MLflow experiment. Reusing an artifact does not require reproducing its original computation.

### 1.1 System responsibilities

| Component                     | Authority                                                                              | Does not own                                            |
| ----------------------------- | -------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| Research workspace            | Investigation source, methodology, configuration composition, supporting files         | MLflow tracking internals or artifact persistence rules |
| MLflow                        | Experiment records, run identities, metrics, parameters, tags, tracking evidence       | EHP-SN scientific compatibility rules                   |
| `ehp_sn`                      | Artifact references, repository persistence, integrity, generic provenance contracts   | TEM algorithms or the workspace layout                  |
| `ehp_research`                | Scientific definitions, producers, models, training, evaluation, scientific validation | MLflow experiment identity                              |
| External scientific libraries | Their respective algorithms, data sources, or generator implementations                | EHP-SN artifact identity                                |

The intended dependency architecture is:

\#chatgpt-mermaid-\_r_tf\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_tf\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_tf\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_tf\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_tf\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_tf\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_tf\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_tf\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_tf\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_tf\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_tf\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_tf\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_tf\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_tf\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_tf\_ p{margin:0;}#chatgpt-mermaid-\_r_tf\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_tf\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_tf\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_tf\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_tf\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_tf\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_tf\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_tf\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_tf\_ .nodeLabel,#chatgpt-mermaid-\_r_tf\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_tf\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_tf\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_tf\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_tf\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_tf\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_tf\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_tf\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_tf\_ .node rect,#chatgpt-mermaid-\_r_tf\_ .node circle,#chatgpt-mermaid-\_r_tf\_ .node ellipse,#chatgpt-mermaid-\_r_tf\_ .node polygon,#chatgpt-mermaid-\_r_tf\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_tf\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_tf\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_tf\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_tf\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_tf\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_tf\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_tf\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_tf\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_tf\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_tf\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_tf\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_tf\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_tf\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_tf\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_tf\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_tf\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_tf\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_tf\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_tf\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_tf\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_tf\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_tf\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_tf\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_tf\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_tf\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_tf\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_tf\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_tf\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_tf\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_tf\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_tf\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_tf\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«application»Workspace+experiment definitions+configuration files+Python methodologies+other research resources«external tracking system»MLflow+experiments+runs+metrics+tracking artifacts«Python library»EHPSN+artifact references+artifact repository+integrity+provenance«Python library»EHPResearch+scientific definitions+scientific operations+scientific validationtracks executionsexecutes methodsresolves artifactsuses contracts

This is a UML dependency diagram, not a proposed Python class hierarchy. In particular, the workspace need not inherit from any `Workspace` class, and there is no requirement for an EHP-SN experiment manager.

The important architectural property is that the workspace is the composition root: it selects concrete scientific functionality and infrastructure, while neither library dictates the application's structure.

## 2. What exactly is an experiment?

The main terminological issue is that experiment describes different levels of scientific work.

MLflow uses an experiment primarily as an organizational entity for tracking related runs and models. It already supports experiment descriptions through tags, individual run metadata, parameters, metrics, artifacts, and dataset inputs.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.mlflow.org&sz=32)

MLflow AI Platform

+1

Your proposed experiment is compatible with that concept, but has an additional source-defined scientific methodology.

There should not be two competing experiment entities.

### 2.1 One logical experiment, two representations

Workspace representation

`arena-tem`

- Investigation metadata
- Executable Python methodology
- Supported configurations
- Scientific documentation
- Source revision

MLflow representation

`arena-tem`

- MLflow experiment ID
- Tracked executions
- Run parameters and metrics
- Logged execution evidence
- Run status and outputs

Both describe the same investigation. Neither representation completely replaces the other.

The workspace provides how to conduct the investigation. MLflow records what happened when it was conducted.

An MLflow experiment can exist without any EHP-SN workspace. Conversely, an EHP-SN source definition can exist before its MLflow experiment record has been created.

The correspondence is established when the workspace resolves the named experiment against a configured MLflow tracking backend.

### 2.2 Experiment identity

I would keep the vocabulary deliberately small.

| Identifier                | Meaning                                                                 |
| ------------------------- | ----------------------------------------------------------------------- |
| Experiment name           | Portable logical name declared by workspace source, such as `arena-tem` |
| MLflow experiment ID      | Identifier assigned by the selected tracking backend                    |
| Tracking backend          | The MLflow environment in which experiment IDs have meaning             |
| MLflow run ID             | Identifier of one execution                                             |
| Configuration name        | Human-readable designation of a scientific setup, not a run ID          |
| EHP-SN artifact reference | Independent identifier of a persistent scientific artifact              |

I would not introduce `ExperimentIdentity` as a second public concept alongside MLflow's experiment ID.

Within one tracking backend, MLflow's experiment ID already identifies the tracking record. The workspace's experiment name is used to find that record.

The distinction is:

\#chatgpt-mermaid-\_r_to\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_to\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_to\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_to\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_to\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_to\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_to\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_to\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_to\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_to\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_to\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_to\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_to\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_to\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_to\_ p{margin:0;}#chatgpt-mermaid-\_r_to\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_to\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_to\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_to\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_to\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_to\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_to\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_to\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_to\_ .nodeLabel,#chatgpt-mermaid-\_r_to\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_to\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_to\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_to\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_to\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_to\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_to\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_to\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_to\_ .node rect,#chatgpt-mermaid-\_r_to\_ .node circle,#chatgpt-mermaid-\_r_to\_ .node ellipse,#chatgpt-mermaid-\_r_to\_ .node polygon,#chatgpt-mermaid-\_r_to\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_to\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_to\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_to\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_to\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_to\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_to\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_to\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_to\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_to\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_to\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_to\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_to\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_to\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_to\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_to\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_to\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_to\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_to\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_to\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_to\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_to\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_to\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_to\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_to\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_to\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_to\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_to\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_to\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_to\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_to\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_to\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_to\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_to\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_to\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_to\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_to\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_to\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_to\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_to\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_to\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_to\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_to\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_to\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_to\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_to\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_to\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_to\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_to\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_to\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_to\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_to\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_to\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_to\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_to\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«workspace definition»SourceExperiment+name: str+description: str+methodology source«tracked entity»MLflowExperiment+experiment_id: str+name: str«tracked execution»MLflowRun+run_id: str+experiment_id: str+status: str«source document»ExperimentConfiguration+name: str+scientific settings+artifact bindingsresolves to in backendsupportscontainsexecuted snapshot of1110..\*10..\*0..\*1

The last relationship is conceptual: an MLflow run preserves evidence of the selected configuration and its resolved values. It must not depend on the current, mutable contents of a configuration file.

### 2.3 What MLflow is missing for this use case

MLflow does not lack experiment identity or execution tracking. What it lacks as a built-in requirement is your particular scientific source and artifact contract.

| Requirement               | Existing MLflow facility                    | Additional EHP-SN/workspace responsibility                                             |
| ------------------------- | ------------------------------------------- | -------------------------------------------------------------------------------------- |
| Group related runs        | Experiment                                  | Bind experiment name to authoritative source                                           |
| Track executions          | Run                                         | Define the executable scientific methodology                                           |
| Track parameters          | Parameters and run artifacts                | Resolve and validate composite scientific TOML configuration                           |
| Log datasets              | Dataset-input tracking                      | Enforce EHP-SN corpus contracts and exact artifact references                          |
| Store outputs             | Tracking artifact storage, model facilities | Publish independently reusable scientific artifacts                                    |
| Record provenance         | Source tags and user-logged evidence        | Capture typed scientific dependencies and contract versions                            |
| Reproduce scientific work | Recorded run evidence                       | Preserve methodology, effective configuration, source state, and reusable dependencies |

MLflow's facilities should be used rather than reimplemented.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://mlflow.org&sz=32)

MLflow AI Platform

+1

There is, however, one important design qualification: being tracked by MLflow does not imply that an experiment is reproducible. Reproducibility requires sufficiently complete execution evidence and access to its dependencies.

## 3. Research workspace: organizational freedom

The workspace can contain any number of directories, Python packages, scientific utilities, and experiments.

For the first consumer, I understand this illustrative arrangement:

```
research-workspace/
├── pyproject.toml
├── README.md
│
├── experiments/
│   └── arena-tem/
│       ├── README.md
│       ├── experiment.toml
│       ├── run.py
│       ├── configurations/
│       │   ├── baseline.toml
│       │   └── ablation.toml
│       ├── analyses/
│       ├── figures/
│       ├── notebooks/
│       ├── tests/
│       └── docs/
│
├── models/             # Optional source implementations
├── research_tools/     # Optional reusable workspace code
├── tests/              # Optional cross-experiment tests
├── docs/               # Optional documentation
└── logs/               # Optional operational diagnostics
```

None of these directory names is a required `ehp_sn` convention.

The experiment directory is simply a source-controlled unit of scientific methodology. It is not an artifact repository.

The ability to add more directories is important, but it is not necessary to define all possible future directories in advance.

Three rules make that extensibility practical:

First, use explicit source locations. The program should not rely on the process working directory to find files. For example, `run.py` can locate its experiment definition using `Path(__file__).resolve().parent`.

Second, make configuration references local to the document declaring them. If `baseline.toml` references `training/baseline.toml`, the path convention should identify its base directory unambiguously. Under the proposed convention, it is relative to `baseline.toml`, not automatically relative to the experiment root.

Third, distinguish source outputs from generated results. An analysis script or manually curated figure source may belong in Git. A generated evaluation corpus, trained checkpoint, or final scientific analysis result must have an authoritative artifact identity independently of that source tree.

This is more flexible than making `experiments/`, `models/`, or `docs/` part of the core framework API.

## 4. Three documents, three responsibilities

I understand the intended experiment interface as a division between stable investigation metadata, selected scientific configuration, and executable methodology.

`experiment.toml`

What investigation is this?

Identity, purpose, and stable methodological metadata.

`configurations/baseline.toml`

Under which scientific conditions should this execution run?

Selected inputs, methods, models, and protocol configurations.

`run.py`

How is the scientific procedure executed?

Direct Python composition of scientific operations and tracking.

The files are related but do not have interchangeable responsibilities.

Most importantly, the experiment definition does not choose one particular training configuration merely because training is part of the methodology.

### 4.1 `experiment.toml`: the experiment's stable definition

I would start with:

```
[experiment]
name = "arena-tem"
description = "TEM learning and generalization on Arena navigation tasks."
```

This is sufficient for identifying the investigation and expressing its purpose.

You also identified authors and model information as potential metadata. I distinguish two cases.

Authors are naturally experiment-level metadata. They describe the investigation itself, so extending the schema with `authors` is reasonable.

Model is experiment-level metadata only if the model family is genuinely an invariant of the investigation. For `arena-tem`, identifying TEM as the investigation's subject is appropriate. However, a model comparison experiment might test TEM, HRM, and several alternative architectures. Making `[model]` mandatory in the experiment definition would be incorrect.

An extended, still small proposal is:

```
[experiment]
name = "arena-tem"
description = "TEM learning and generalization on Arena navigation tasks."
authors = ["Researcher A", "Researcher B"]

[scientific_context]
subject = "TEM"
research_area = "allocentric-navigation"
```

`scientific_context` is provisional. It expresses descriptive research metadata, not a required scientific operation selection.

I would avoid putting any of the following in this file:

```
# Not experiment-level metadata
training_configuration = "training/baseline.toml"
evaluation_configuration = "evaluation/baseline.toml"
task_corpus = "artifact:..."
batch_size = 128
learning_rate = 0.001
```

These define a particular condition or execution and therefore belong in the selected configuration.

I would also exclude the MLflow tracking URI, experiment ID, local artifact store path, and Git checkout path from this document. Those are deployment or execution-context concerns.

### 4.2 Stable metadata versus varying model selection

The conceptual distinction is:

| Property                    | Experiment definition | Configuration                    |
| --------------------------- | --------------------- | -------------------------------- |
| Investigation name          | Yes                   | No                               |
| Description and authors     | Yes                   | No                               |
| Research subject            | Yes, if stable        | Optional                         |
| Model family                | Optional, if stable   | Yes, when selected per run       |
| Model architecture settings | No                    | Yes                              |
| Training protocol           | No                    | Yes                              |
| Evaluation protocol         | No                    | Yes                              |
| Exact corpus references     | No                    | Yes                              |
| Run display name            | No                    | Optional                         |
| Effective random seeds      | No                    | Yes, including resolved defaults |

This avoids the situation where an experiment's supposedly stable identity changes every time a researcher tests a new protocol.

### 4.3 One correction to the term “central configuration”

You describe `experiment.toml` as the central configuration for each experiment, but also want to exclude configuration-specific settings from it.

I interpret central as the authoritative experiment-definition document, not the document that lists or controls every configuration.

That distinction is significant.

`experiment.toml` answers which investigation a program belongs to. A separately selected configuration determines which scientific conditions the program executes.

There is no need for `experiment.toml` to enumerate all available configurations. They can be discovered through workspace conventions or selected explicitly by the caller, without making their directory names part of the framework contract.

## 5. The experiment configuration: one selected scientific condition

The configuration file is where the experiment begins to reference specific scientific artifacts and implementations.

For example:

```
# configurations/baseline.toml

[configuration]
name = "baseline"
description = "Baseline TEM learning and evaluation."

[artifacts]
task_corpus = "artifact:<exact-arena-corpus-reference>"

[model]
definition = "tem"
configuration = "models/tem.toml"

[training]
configuration = "training/baseline.toml"

[evaluation]
configuration = "evaluation/baseline.toml"

[tracking]
run_name = "baseline"
```

This format separates scientific roles from physical implementation details.

`task_corpus` means that the selected artifact fulfills the semantic role of the task corpus consumed by this experiment.

`model.definition` identifies the scientific model family or definition. The adjacent `configuration` points to the settings for this selected model variant.

`training.configuration` and `evaluation.configuration` select independently reusable scientific protocol configurations.

All of these are inputs to the Python methodology. They do not themselves form a workflow.

### 5.1 Configurations are experiment-specific, not universally prescribed

Consider three different investigations:

| Experiment           | Relevant configuration                                                         |
| -------------------- | ------------------------------------------------------------------------------ |
| `arena-tem`          | Task corpus, TEM model, training protocol, evaluation protocol                 |
| `dungeon-generation` | Generator resource, Dungeon conversion configuration, validation policy        |
| `model-comparison`   | Several existing trained-model artifacts, evaluation corpus, analysis protocol |

These experiments should not be required to use identical TOML sections.

The commonality is that each configuration resolves a particular set of scientific inputs and settings, which are then consumed by ordinary Python code.

A configuration is not restricted to one task corpus, one model, or one evaluation. Those were choices in the `arena-tem` example, not system-wide cardinality constraints.

### 5.2 Configuration dependencies

A configuration may reference further configuration files.

For instance:

```
baseline.toml
    |
    +-- models/tem.toml
    |
    +-- training/baseline.toml
    |
    +-- evaluation/baseline.toml
    |
    +-- artifact:<arena-corpus-reference>
```

The first three references lead to source-controlled configuration documents. The fourth leads to an independently managed scientific artifact.

These are two distinct kinds of dependency:

| Dependency                | Resolution                                             | Validation                                                |
| ------------------------- | ------------------------------------------------------ | --------------------------------------------------------- |
| Source configuration file | Relative path or explicitly supported source reference | Appropriate scientific configuration schema               |
| Scientific artifact       | EHP-SN `ArtifactRef`                                   | Repository integrity followed by scientific compatibility |

Source configuration files must not be treated as artifacts merely because both are referenced using strings.

### 5.3 Requested, validated, and effective configuration

I distinguish these states:

\#chatgpt-mermaid-\_r_v5\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_v5\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_v5\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_v5\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_v5\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_v5\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_v5\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_v5\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_v5\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_v5\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_v5\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_v5\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_v5\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_v5\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_v5\_ p{margin:0;}#chatgpt-mermaid-\_r_v5\_ defs [id$="-barbEnd"]{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_v5\_ g.stateGroup text{fill:rgb(31, 78, 148);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_v5\_ g.stateGroup text{fill:rgb(237, 237, 237);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_v5\_ g.stateGroup .state-title{font-weight:bolder;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_v5\_ g.stateGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_v5\_ g.stateGroup line{stroke:rgb(175, 175, 175);stroke-width:1;}#chatgpt-mermaid-\_r_v5\_ .transition{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_v5\_ .stateGroup .composit{fill:transparent;border-bottom:1px;}#chatgpt-mermaid-\_r_v5\_ .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#chatgpt-mermaid-\_r_v5\_ .state-note{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_v5\_ .state-note text{fill:rgb(237, 237, 237);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_v5\_ .stateLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_v5\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_v5\_ .edgeLabel{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_v5\_ .edgeLabel p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_v5\_ .edgeLabel rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_v5\_ .edgeLabel .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_v5\_ .label div .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_v5\_ .stateLabel text{fill:rgb(237, 237, 237);font-size:10px;font-weight:bold;}#chatgpt-mermaid-\_r_v5\_ .node circle.state-start{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_v5\_ .node .fork-join{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_v5\_ .node circle.state-end{fill:rgb(31, 78, 148);stroke:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_v5\_ .end-state-inner{fill:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_v5\_ .node rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_v5\_ .node polygon{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_v5\_ [id$="-barbEnd"]{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_v5\_ .statediagram-cluster rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_v5\_ .cluster-label,#chatgpt-mermaid-\_r_v5\_ .nodeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_v5\_ .statediagram-cluster rect.outer{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_v5\_ .statediagram-state .divider{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_v5\_ .statediagram-state .title-state{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_v5\_ .statediagram-cluster.statediagram-cluster .inner{fill:transparent;}#chatgpt-mermaid-\_r_v5\_ .statediagram-cluster.statediagram-cluster-alt .inner{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_v5\_ .statediagram-cluster .inner{rx:0;ry:0;}#chatgpt-mermaid-\_r_v5\_ .statediagram-state rect.basic{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_v5\_ .statediagram-state rect.divider{stroke-dasharray:10,10;fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_v5\_ .note-edge{stroke-dasharray:5;}#chatgpt-mermaid-\_r_v5\_ .statediagram-note rect{fill:rgb(48, 48, 48);stroke:rgb(58, 132, 63);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_v5\_ .statediagram-note rect{fill:rgb(48, 48, 48);stroke:rgb(58, 132, 63);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_v5\_ .statediagram-note text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_v5\_ .statediagram-note .nodeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_v5\_ .statediagram .edgeLabel{color:red;}#chatgpt-mermaid-\_r_v5\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_v5\_ [id$="-dependencyEnd"]{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);stroke-width:1;}#chatgpt-mermaid-\_r_v5\_ .statediagramTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].statediagram-cluster rect{fill:rgb(9, 23, 44);stroke:url(#chatgpt-mermaid-\_r_v5\_-gradient);stroke-width:1;}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].statediagram-cluster rect.outer{rx:5px;ry:5px;filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_v5\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_v5\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_v5\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_v5\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_v5\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_v5\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_v5\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_v5\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}RequestedParsedValidatedResolvedEffectiveRecordedRejectedLoad source documentsValidate scientific settingsBind exact dependenciesApply documented defaultsCapture execution evidenceInvalid sourceInvalid configurationMissing dependencyIncompatible inputs

This state diagram describes configuration preparation, not the full experiment execution lifecycle.

A configured optimizer with no explicit default learning rate may become a fully resolved optimizer configuration after scientific validation. The effective value is what belongs in the execution record.

The resulting execution configuration should contain concrete values rather than unresolved source paths wherever possible.

Scientific libraries determine their own effective settings. `ehp_sn` should not silently interpret TEM-specific defaults.

## 6. `run.py`: the executable methodology

The main consumer-facing requirement is that an experiment's Python source reads like the actual scientific procedure.

For `arena-tem`, the methodology is:

1. Load experiment metadata and the selected configuration.
2. Resolve scientific settings and exact artifact dependencies.
3. Validate compatibility before expensive execution.
4. Establish an MLflow experiment and run.
5. Record sufficient execution evidence.
6. Train TEM using the selected corpus.
7. Validate and publish the trained model.
8. Evaluate the model.
9. Validate and publish the evaluation result.
10. Record scientific outputs and numerical metrics in MLflow.

This order is specific to the example. It does not become a mandatory framework pipeline.

### 6.1 Proposed public imports

Here is the library boundary I expect the consumer to see:

```
from pathlib import Pathimport mlflowfrom ehp_sn import ArtifactRef, ArtifactRepositoryfrom ehp_research.models.tem import TEMfrom ehp_research.training.tem import train_temfrom ehp_research.evaluation import evaluate_model
```

The `ehp_sn` and `ehp_research` symbols are candidate public APIs. They are not assertions about current implementations.

The intent is that:

- `ArtifactRef` represents a stable scientific artifact reference.
- `ArtifactRepository` resolves existing artifacts and manages publication.
- `TEM` supplies TEM-related model behavior and contracts.
- `train_tem` implements the scientific training operation.
- `evaluate_model` performs the scientific evaluation.

The actual naming may change after writing and reviewing complete consumer usage files.

The most important point is the dependency direction: `run.py` imports reusable scientific functions; the framework does not import or interpret `run.py`.

### 6.2 Workspace-owned configuration logic

I would keep the experiment-specific source parsing outside `ehp_sn` initially:

```
from experiment_config import (    load_experiment,    load_configuration,    resolve_scientific_settings,    capture_execution_evidence,)
```

This is illustrative workspace code, not another required framework package.

`load_experiment()` handles the small experiment metadata schema.

`load_configuration()` handles the selected experiment configuration.

`resolve_scientific_settings()` delegates scientific validation to appropriate model/training/evaluation implementations.

`capture_execution_evidence()` gathers the resolved source state, environment, and input references for MLflow logging.

These concerns are useful to isolate from `run.py` without introducing a general-purpose experiment framework.

### 6.3 Conceptual consumer `run.py`

The following is a deliberately concrete Stage 1 interface sketch. It shows the expected public usage, including imports, settings, artifact resolution, training, evaluation, and MLflow tracking. The non-MLflow interfaces are proposed, not yet implemented or finalized.

```
"""Arena–TEM experiment methodology.Stage 1 consumer-first interface proposal.Scientific library symbols and result shapes are provisional."""from pathlib import Pathimport mlflowfrom ehp_sn import ArtifactRef, ArtifactRepositoryfrom ehp_research.models.tem import TEMfrom ehp_research.training.tem import train_temfrom ehp_research.evaluation import evaluate_modelfrom experiment_config import (    load_experiment,    load_configuration,    resolve_scientific_settings,    capture_execution_evidence,)EXPERIMENT_ROOT = Path(__file__).resolve().parentdef run(configuration_path: Path) -> None:    # Resolve source independently of the current working directory.    experiment = load_experiment(        EXPERIMENT_ROOT / "experiment.toml"    )    configuration = load_configuration(        configuration_path.resolve()    )
```

This sketch deliberately has no `ExperimentManager`, no generic workflow interpreter, and no hidden automatic creation of scientific dependencies.

Several signatures remain provisional: the semantics of `repository.publish()`, the representation of a model artifact, the evaluation operation's access to model content, and the source configuration utilities.

The sketch also simplifies failure recovery. Logging inputs and outputs as separate documents shows how evidence can accumulate, but a production contract will need a consistent authoritative manifest or reconciliation mechanism.

### 6.4 Why `run.py` should use Python rather than a workflow schema

Consider:

```
training_result = train_tem(...)model_ref = repository.publish(...)evaluation_result = evaluate_model(...)
```

This is immediately understandable. Each operation is a normal Python call that can be independently tested.

An alternative would be to define the entire procedure in TOML or a custom operation graph, and then implement a runner that interprets it.

I do not think the current requirements justify that alternative.

The configuration should control selection and settings. Python should control execution and scientific composition.

## 7. UML — sequence of experiment execution

This sequence diagram represents the architecture at the level of system responsibilities rather than exact Python function signatures.

MLflowehp_researchehp_sn repositoryWorkspace configurationWorkspace run.pyMLflowehp_researchehp_sn repositoryWorkspace configurationWorkspace run.py#chatgpt-mermaid-\_r_10a\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_10a\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_10a\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_10a\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_10a\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_10a\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_10a\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_10a\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_10a\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_10a\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_10a\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_10a\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_10a\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_10a\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_10a\_ p{margin:0;}#chatgpt-mermaid-\_r_10a\_ .actor{stroke:rgb(31, 78, 148);fill:rgb(9, 23, 44);stroke-width:1;}#chatgpt-mermaid-\_r_10a\_ rect.actor.outer-path[data-look="neo"]{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10a\_ rect.note[data-look="neo"]{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10a\_ text.actor>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_10a\_ .actor-line{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_10a\_ .innerArc{stroke-width:1.5;stroke-dasharray:none;}#chatgpt-mermaid-\_r_10a\_ .messageLine0{stroke-width:1.5;stroke-dasharray:none;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_10a\_ .messageLine1{stroke-width:1.5;stroke-dasharray:2,2;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_10a\_ [id$="-arrowhead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_10a\_ .sequenceNumber{fill:#505050;}#chatgpt-mermaid-\_r_10a\_ [id$="-sequencenumber"]{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_10a\_ [id$="-crosshead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_10a\_ .messageText{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_10a\_ .labelBox{stroke:rgba(255, 255, 255, 0.15);fill:rgb(0, 0, 0);filter:none;}#chatgpt-mermaid-\_r_10a\_ .labelText,#chatgpt-mermaid-\_r_10a\_ .labelText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_10a\_ .loopText,#chatgpt-mermaid-\_r_10a\_ .loopText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_10a\_ .sectionTitle,#chatgpt-mermaid-\_r_10a\_ .sectionTitle>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_10a\_ .loopLine{stroke-width:2px;stroke-dasharray:2,2;stroke:rgba(255, 255, 255, 0.15);fill:rgba(255, 255, 255, 0.15);}#chatgpt-mermaid-\_r_10a\_ .note{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_10a\_ .noteText,#chatgpt-mermaid-\_r_10a\_ .noteText>tspan{fill:rgb(237, 237, 237);stroke:none;font-weight:normal;}#chatgpt-mermaid-\_r_10a\_ .activation0{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_10a\_ .activation1{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_10a\_ .activation2{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_10a\_ .actorPopupMenu{position:absolute;}#chatgpt-mermaid-\_r_10a\_ .actorPopupMenuPanel{position:absolute;fill:rgb(9, 23, 44);box-shadow:0px 8px 16px 0px rgba(0,0,0,0.2);filter:drop-shadow(3px 5px 2px rgb(0 0 0 / 0.4));}#chatgpt-mermaid-\_r_10a\_ .actor-man circle,#chatgpt-mermaid-\_r_10a\_ line{fill:rgb(9, 23, 44);stroke-width:2px;}#chatgpt-mermaid-\_r_10a\_ g rect.rect{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_10a\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_10a\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_10a\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_10a\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_10a\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10a\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_10a\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10a\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}ResearcherExecute selected configuration1Load experiment.toml2Experiment metadata3Load selected configuration4Scientific settings and artifact refs5Validate scientific settings6Effective settings7Resolve and verify corpus ref8Verified corpus9Validate corpus compatibility10Compatible11Resolve experiment name12MLflow experiment ID13Start run14MLflow run ID15Record resolved inputs and source evidence16Train TEM using corpus17Training result18Validate and publish model19Model artifact ref20Record model reference21Evaluate model22Evaluation result23Validate and publish evaluation24Evaluation artifact ref25Record metrics and final output refs26Complete run27Tracked execution28Run ID and result references29Researcher

One distinction is worth emphasizing. The repository can enforce generic integrity, but it should not independently invent the scientific validation rule for a trained TEM model. Those rules belong to the corresponding scientific definitions. The publication interface must therefore make the boundary between scientific validation and repository commit explicit.

This diagram describes the successful path. Missing or incompatible inputs should fail before expensive training. Failures during computation or publication must leave the MLflow run accurately marked and preserve evidence of what was already completed.

## 8. Scientific artifacts and their independence from MLflow

The scientific artifact architecture is not subordinate to the experiment directory or the MLflow run-artifact directory.

A scientific artifact can be created outside a tracked experiment, produced during one experiment, consumed by many others, and preserved independently of their execution histories.

For example:

\#chatgpt-mermaid-\_r_10j\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_10j\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_10j\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_10j\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_10j\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_10j\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_10j\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_10j\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_10j\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_10j\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_10j\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_10j\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_10j\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_10j\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_10j\_ p{margin:0;}#chatgpt-mermaid-\_r_10j\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_10j\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_10j\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_10j\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_10j\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_10j\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_10j\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_10j\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_10j\_ .nodeLabel,#chatgpt-mermaid-\_r_10j\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_10j\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_10j\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_10j\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_10j\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_10j\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_10j\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_10j\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_10j\_ .node rect,#chatgpt-mermaid-\_r_10j\_ .node circle,#chatgpt-mermaid-\_r_10j\_ .node ellipse,#chatgpt-mermaid-\_r_10j\_ .node polygon,#chatgpt-mermaid-\_r_10j\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_10j\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_10j\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_10j\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_10j\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_10j\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_10j\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_10j\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_10j\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_10j\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_10j\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_10j\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_10j\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_10j\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_10j\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_10j\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_10j\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_10j\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_10j\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_10j\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_10j\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_10j\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_10j\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_10j\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_10j\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_10j\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_10j\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_10j\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_10j\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_10j\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10j\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_10j\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_10j\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}«EHP-SN task artifact»ArenaCorpus+artifact_ref+content_contract+provenance«EHP-SN model artifact»TrainedTEM+artifact_ref+content_contract+provenance«EHP-SN evaluation artifact»EvaluationResult+artifact_ref+content_contract+provenance«scientific operation»TEMTraining«scientific operation»TEMEvaluation«tracked execution»MLflowRun+run_id+statusconsumes task_corpusproducesconsumes modelconsumesevaluation_corpusproducesrecords input refrecords output refrecords output ref

Notice that an MLflow run does not own the corpus, model, or evaluation artifact. It records their participation in that execution.

This allows two different experiment configurations to use the same Arena corpus:

Baseline run

MLflow run A

Arena corpus

Exact artifact reference X

Ablation run

MLflow run B

Arena corpus

Same artifact reference X

No corpus copy is required.

### 8.1 Artifact identity is not experiment identity

I would preserve these separate identifiers:

| Identity                        | Purpose                                                     |
| ------------------------------- | ----------------------------------------------------------- |
| MLflow experiment ID            | Identifies the investigation in a tracking backend          |
| MLflow run ID                   | Identifies one execution                                    |
| Scientific artifact reference   | Identifies a reusable persistent scientific result          |
| Scientific definition reference | Identifies the scientific producer or applicable definition |
| Content digest                  | Verifies particular bytes or canonical content              |
| Operation execution evidence    | Describes how a scientific result was generated             |

A trained model is not identified by its MLflow run ID simply because that run generated it.

Likewise, the same scientific artifact can participate in multiple runs without changing its identity.

### 8.2 MLflow does have model and artifact management

One qualification is necessary: MLflow is not limited to scalar metrics or miscellaneous log files. It has native model logging, model identities, registries, and artifact storage.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://mlflow.org&sz=32)

MLflow AI Platform

+1

Therefore, a separate EHP-SN repository is a conscious architectural choice, not evidence that MLflow cannot store a trained model.

The justification for an EHP-SN artifact repository is that it provides a consistent scientific contract across resources, substrates, task corpora, trained models, evaluations, and other results—even those that are not naturally represented as MLflow models.

This also means we should avoid implementing an unnecessary duplicate of the MLflow Model Registry. A future integration can associate a registered MLflow model with its EHP-SN scientific artifact, if a real consumer requires both representations.

## 9. Execution evidence and reproducibility

The selected TOML configuration is not, by itself, sufficient to reproduce a run.

It can contain file references, omitted parameters that rely on defaults, artifact bindings, and settings that are transformed during scientific validation.

I understand that an MLflow run must capture a stable record of the effective execution context.

### 9.1 Execution manifest

A proposed representation:

```
{
  "experiment": {
    "name": "arena-tem"
  },
  "execution": {
    "configuration_name": "baseline",
    "mlflow_run_id": "<run-id>"
  },
  "source": {
    "revision": "<git-commit>",
    "working_tree_clean": true
  },
  "configuration": {
    "resolved": {
      "model": {},
      "training": {},
      "evaluation": {}
    }
  },
  "inputs": {
    "task_corpus": {
      "artifact_ref": "<arena-corpus-ref>",
      "content_contract": "<contract-version>",
      "content_digest": "<verified-digest>"
    }
  },
  "outputs": {
    "model": {
      "artifact_ref": "<model-ref>"
    },
    "evaluation": {
      "artifact_ref": "<evaluation-ref>"
    }
  }
}
```

This example illustrates the structure, not a finalized schema.

Its central properties are:

- The scientific input dependencies are recorded using their semantic roles.
- Effective scientific settings are captured, rather than only configuration file paths.
- The source revision is recorded together with relevant working-tree state.
- Published output references identify independently persistent artifacts.
- The manifest belongs to one execution, not to the current state of the experiment definition.

Where execution depends on additional inputs—package versions, source archives, external services, stochastic state, hardware or numerical backends—the required evidence must be chosen according to the reproducibility standard of the scientific operation.

A Git commit alone does not capture uncommitted changes. Similarly, an exact seed does not guarantee bitwise-identical GPU training.

### 9.2 Input and output evidence have different timing

A run should preserve the input manifest early, before scientific computation.

Outputs become available progressively and must be recorded only after successful publication.

This leads to an important failure model:

\#chatgpt-mermaid-\_r_113\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_113\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_113\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_113\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_113\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_113\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_113\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_113\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_113\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_113\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_113\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_113\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_113\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_113\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_113\_ p{margin:0;}#chatgpt-mermaid-\_r_113\_ defs [id$="-barbEnd"]{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_113\_ g.stateGroup text{fill:rgb(31, 78, 148);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_113\_ g.stateGroup text{fill:rgb(237, 237, 237);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_113\_ g.stateGroup .state-title{font-weight:bolder;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_113\_ g.stateGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_113\_ g.stateGroup line{stroke:rgb(175, 175, 175);stroke-width:1;}#chatgpt-mermaid-\_r_113\_ .transition{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_113\_ .stateGroup .composit{fill:transparent;border-bottom:1px;}#chatgpt-mermaid-\_r_113\_ .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#chatgpt-mermaid-\_r_113\_ .state-note{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_113\_ .state-note text{fill:rgb(237, 237, 237);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_113\_ .stateLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_113\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_113\_ .edgeLabel{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_113\_ .edgeLabel p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_113\_ .edgeLabel rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_113\_ .edgeLabel .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_113\_ .label div .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_113\_ .stateLabel text{fill:rgb(237, 237, 237);font-size:10px;font-weight:bold;}#chatgpt-mermaid-\_r_113\_ .node circle.state-start{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_113\_ .node .fork-join{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_113\_ .node circle.state-end{fill:rgb(31, 78, 148);stroke:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_113\_ .end-state-inner{fill:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_113\_ .node rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_113\_ .node polygon{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_113\_ [id$="-barbEnd"]{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_113\_ .statediagram-cluster rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_113\_ .cluster-label,#chatgpt-mermaid-\_r_113\_ .nodeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_113\_ .statediagram-cluster rect.outer{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_113\_ .statediagram-state .divider{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_113\_ .statediagram-state .title-state{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_113\_ .statediagram-cluster.statediagram-cluster .inner{fill:transparent;}#chatgpt-mermaid-\_r_113\_ .statediagram-cluster.statediagram-cluster-alt .inner{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_113\_ .statediagram-cluster .inner{rx:0;ry:0;}#chatgpt-mermaid-\_r_113\_ .statediagram-state rect.basic{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_113\_ .statediagram-state rect.divider{stroke-dasharray:10,10;fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_113\_ .note-edge{stroke-dasharray:5;}#chatgpt-mermaid-\_r_113\_ .statediagram-note rect{fill:rgb(48, 48, 48);stroke:rgb(58, 132, 63);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_113\_ .statediagram-note rect{fill:rgb(48, 48, 48);stroke:rgb(58, 132, 63);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_113\_ .statediagram-note text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_113\_ .statediagram-note .nodeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_113\_ .statediagram .edgeLabel{color:red;}#chatgpt-mermaid-\_r_113\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_113\_ [id$="-dependencyEnd"]{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);stroke-width:1;}#chatgpt-mermaid-\_r_113\_ .statediagramTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].statediagram-cluster rect{fill:rgb(9, 23, 44);stroke:url(#chatgpt-mermaid-\_r_113\_-gradient);stroke-width:1;}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].statediagram-cluster rect.outer{rx:5px;ry:5px;filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_113\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_113\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_113\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_113\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_113\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_113\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_113\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_113\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_113\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_113\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}StartedInputsRecordedExecutingOutputsPublishedEvidenceReconciledFinishedFailedIncompleteTrackingRepair tracking evidence

The `IncompleteTracking` state is an EHP-SN execution-evidence concept, not a new MLflow run status.

MLflow and EHP-SN do not share one atomic transaction. For instance, the model artifact might have been committed successfully while a subsequent MLflow logging call fails.

We should retain the valid scientific artifact and provide a reconciliation path rather than deleting the artifact or pretending the experiment completed normally.

This does not justify introducing a workflow engine. It just requires that publication results and run evidence be recoverable.

## 10. The scientific operation graph remains more general than an experiment

An `arena-tem` experiment may perform training followed by evaluation, but the wider EHP-SN scientific system supports other forms of research.

For example:

| Scientific component | Producer or source                                  | Result                               |
| -------------------- | --------------------------------------------------- | ------------------------------------ |
| DungeonGen           | External generator integration                      | Resource artifact                    |
| Dungeon              | Consumes DungeonGen resource                        | Raster-topology substrate artifact   |
| Dagflow              | Independent scientific generator                    | Graph substrate artifact             |
| ObsField             | Independent scientific generator                    | Categorical-field substrate artifact |
| Flaitenberger        | External source integration                         | Resource artifact                    |
| MazeHard             | Consumes Flaitenberger resource                     | Task corpus artifact                 |
| Arena                | Consumes scientifically compatible substrate inputs | Task corpus artifact                 |
| TEM training         | Consumes task corpus and training settings          | Trained model artifact               |

Maze-ND remains an external resource integration rather than a substrate, and there is no need to invent a downstream operation for it at this stage.

These scientific dependencies do not all belong to one MLflow experiment. They may be established by independent Python invocations, notebooks, production scripts, or tracked investigations.

This is the broader architecture in which `arena-tem` participates.

MLflow experiments group executions; EHP-SN artifacts connect scientific computations across those experiments.

That is why I would not require every artifact operation to occur inside an MLflow run or require `ehp_research` to depend on MLflow.

## 11. The remaining interface decisions

I consider the separation of responsibilities sufficiently clear, but several details should not be treated as settled until we examine the actual consumer code.

| Concern                  | Current interpretation                             | Decision still needed                       |
| ------------------------ | -------------------------------------------------- | ------------------------------------------- |
| Experiment definition    | Workspace-authored TOML metadata                   | Minimal authoritative field set             |
| Configuration selection  | Separate selectable documents                      | Selection mechanism and naming policy       |
| Configuration resolution | Workspace composition plus scientific validation   | Path and configuration-reference semantics  |
| Experiment execution     | Direct Python code                                 | Exact public function signatures            |
| Artifact reference       | Independent immutable scientific identity          | Concrete reference syntax                   |
| Artifact repository      | Generic persistence, verification and publication  | Transaction and staging API                 |
| Scientific compatibility | Scientific definitions, not repository internals   | How consumers declare required capabilities |
| MLflow correspondence    | Name resolves within selected backend              | Renames and cross-backend migrations        |
| Reproducibility          | Effective settings and exact dependencies recorded | Manifest versioning and environment capture |
| Failure recovery         | Preserve scientific outputs and reconcile tracking | Minimal recovery contract                   |

Three of these decisions are particularly important before implementation.

Artifact publication. We need to know whether scientific operations return fully formed artifact candidates, serialized payloads, or validated production results. The repository should not silently guess their scientific contracts.

Scientific compatibility. `repository.verify()` should establish integrity and generic contract consistency. TEM-specific corpus compatibility must be checked by the appropriate scientific definition, without copying those rules into `ehp_sn`.

Configuration resolution. The experiment configuration can compose different scientific settings documents, but `ehp_sn` should not become a universal parser for TEM, Arena, Dungeon, or other domain-specific TOML structures.

## 12. Final architectural model

The resulting design can be expressed as five responsibilities.

\#chatgpt-mermaid-\_r_11c\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_11c\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_11c\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_11c\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_11c\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11c\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_11c\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_11c\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_11c\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_11c\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_11c\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_11c\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_11c\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_11c\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_11c\_ p{margin:0;}#chatgpt-mermaid-\_r_11c\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_11c\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_11c\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11c\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11c\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_11c\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_11c\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11c\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11c\_ .nodeLabel,#chatgpt-mermaid-\_r_11c\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11c\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_11c\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11c\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_11c\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11c\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_11c\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_11c\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_11c\_ .node rect,#chatgpt-mermaid-\_r_11c\_ .node circle,#chatgpt-mermaid-\_r_11c\_ .node ellipse,#chatgpt-mermaid-\_r_11c\_ .node polygon,#chatgpt-mermaid-\_r_11c\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_11c\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_11c\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_11c\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_11c\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_11c\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_11c\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_11c\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_11c\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_11c\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_11c\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_11c\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_11c\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_11c\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_11c\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_11c\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_11c\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_11c\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_11c\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_11c\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_11c\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_11c\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_11c\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_11c\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_11c\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_11c\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_11c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_11c\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_11c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_11c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_11c\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_11c\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_11c\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}ResearchWorkspaceTrackingScientificSystem«source metadata»ExperimentDefinition+name+description+authors«source configuration»ExperimentConfiguration+name+scientific selections+artifact bindings«executable source»PythonMethodology+run(configuration)MLflowExperiment+experiment_id+nameMLflowRun+run_id+status+metrics«ehp_research»ScientificOperation+validate inputs+execute method«ehp_sn»ArtifactRepository+resolve+verify+publishScientificArtifact+artifact_ref+contract+provenancesupportsdescribed bycorresponds tocontainsresolvesinvokesusesconsumes or producesmanagesrecords references111110..\*110..\*0..\*

The UML classes denote conceptual responsibilities, not mandatory implementations. In particular, the diagram does not establish a universal `ScientificOperation` superclass or a workspace-owned experiment database.

### What I understand as established

The experiment is one logical investigation represented in MLflow and by authoritative workspace source.

`experiment.toml` identifies and describes that investigation. It does not choose the scientific conditions of a particular run.

Each selected experiment configuration declares scientific inputs, model choices, protocol configurations, and other varying settings. The actual configuration schema is determined by that experiment's methodology.

`run.py` is executable Python, not a declarative workflow definition. It composes the reusable scientific functionality exposed by `ehp_research`, resolves artifacts through `ehp_sn`, and records tracking evidence through MLflow.

Scientific artifacts have identities, content contracts, provenance, and persistence independent of their producing or consuming experiments.

The research workspace is unrestricted in its organization. The illustrated folder layout is a convenient consumer design, never an imposed `ehp_sn` package or filesystem convention.

The principal invariant is correspondence: every tracked execution must be attributable to an identifiable scientific methodology, its resolved configuration, its exact input artifacts, and its published results.

That is the Stage 1 architecture I understand. The next design layer is the actual consumer-owned source and its public Python dependencies—not another generic experiment-management abstraction.
