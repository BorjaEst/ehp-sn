# EHP-SN — Usage-first architecture design

Stage 1 — Consumer usage design

The first design objective should be to establish how a researcher uses EHP-SN to produce reproducible scientific artifacts, before deciding how the framework implements configuration resolution, orchestration, repositories, or scientific generation.

Your repository already defines several useful architectural boundaries. However, it also contains assumptions that should be examined before they become permanent public APIs.

## 1. Establishing the system context

EHP-SN consists of three distinct architectural concerns:

| Concern                | Ownership                      | Responsibility                                                                         |
| ---------------------- | ------------------------------ | -------------------------------------------------------------------------------------- |
| Research workflows     | Researcher / experiment author | Select scientific components, configure workflows, request operations, examine results |
| Reusable framework     | `ehp_sn`                       | Expose public operations, coordinate execution, manage artifacts and provenance        |
| Scientific definitions | `ehp_research`                 | Define scientific data, transformations, tasks, models, and validation semantics       |

The first architectural distinction is that `ehp_sn` provides generic workflow infrastructure, while `ehp_research` supplies domain-specific scientific behavior.

The repository-level `config/` and `experiments/` directories should be treated as consuming applications or workspace definitions, not part of the reusable framework.

### An inconsistency in the current documentation

Your README establishes this dependency:

```
ehp_research → ehp_sn
```

Its architecture diagram correctly indicates the same direction, but its responsibilities need interpretation.

A workable dependency arrangement is:

- `ehp_sn` defines framework contracts independently of particular scientific substrates.
- `ehp_research` implements or extends those contracts.
- The workspace composes scientific definitions, resources, and execution configuration.
- Neither package depends on the specific repository's configuration files.

This does not imply that the framework knows how to generate a dungeon, evaluate navigation performance, or interpret a particular maze encoding.

The scientific implementation remains in `ehp_research`.

## 2. UML use-case model

We should start with the system's observable responsibilities rather than its class hierarchy.

UML use-case model, simplified. The researcher can access the system through either Python or the CLI.

This identifies six initial system capabilities: discovery, configuration inspection, planning, building, validation, and artifact inspection.

The remaining workflow stages—tasks, training, evaluation, analysis, and reporting—can be added incrementally without requiring their implementations now.

Important: Use cases identify externally observable behavior. They do not establish a requirement for six distinct service classes, six interfaces, or six internal subsystems.

## 3. UML component architecture

Before defining individual Python classes, we can establish the major components and their dependency relationships.

\#chatgpt-mermaid-\_r_nq\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_nq\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_nq\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_nq\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_nq\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_nq\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_nq\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_nq\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_nq\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_nq\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_nq\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_nq\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_nq\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_nq\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_nq\_ p{margin:0;}#chatgpt-mermaid-\_r_nq\_ g.classGroup text{fill:rgb(31, 78, 148);stroke:none;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:10px;}#chatgpt-mermaid-\_r_nq\_ g.classGroup text .title{font-weight:bolder;}#chatgpt-mermaid-\_r_nq\_ .cluster-label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_nq\_ .cluster-label span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_nq\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_nq\_ .cluster rect{fill:rgb(48, 48, 48);stroke:rgba(255, 255, 255, 0.15);stroke-width:1px;}#chatgpt-mermaid-\_r_nq\_ .cluster text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_nq\_ .cluster span{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_nq\_ .nodeLabel,#chatgpt-mermaid-\_r_nq\_ .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_nq\_ .noteLabel .nodeLabel,#chatgpt-mermaid-\_r_nq\_ .noteLabel .edgeLabel{color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_nq\_ .edgeLabel .label rect{fill:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_nq\_ .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_nq\_ .labelBkg{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_nq\_ .edgeLabel .label span{background:rgb(9, 23, 44);}#chatgpt-mermaid-\_r_nq\_ .classTitle{font-weight:bolder;}#chatgpt-mermaid-\_r_nq\_ .node rect,#chatgpt-mermaid-\_r_nq\_ .node circle,#chatgpt-mermaid-\_r_nq\_ .node ellipse,#chatgpt-mermaid-\_r_nq\_ .node polygon,#chatgpt-mermaid-\_r_nq\_ .node path{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ .divider{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ g.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_nq\_ g.classGroup rect{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_nq\_ g.classGroup line{stroke:rgb(31, 78, 148);stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ .classLabel .box{stroke:none;stroke-width:0;fill:rgb(9, 23, 44);opacity:0.5;}#chatgpt-mermaid-\_r_nq\_ .classLabel .label{fill:rgb(31, 78, 148);font-size:10px;}#chatgpt-mermaid-\_r_nq\_ .relation{stroke:rgb(175, 175, 175);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_nq\_ .dashed-line{stroke-dasharray:3;}#chatgpt-mermaid-\_r_nq\_ .dotted-line{stroke-dasharray:1 2;}#chatgpt-mermaid-\_r_nq\_ [id$="-compositionStart"],#chatgpt-mermaid-\_r_nq\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ [id$="-compositionEnd"],#chatgpt-mermaid-\_r_nq\_ .composition{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_nq\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ [id$="-dependencyEnd"],#chatgpt-mermaid-\_r_nq\_ .dependency{fill:rgb(175, 175, 175)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ [id$="-extensionStart"],#chatgpt-mermaid-\_r_nq\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ [id$="-extensionEnd"],#chatgpt-mermaid-\_r_nq\_ .extension{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ [id$="-aggregationStart"],#chatgpt-mermaid-\_r_nq\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ [id$="-aggregationEnd"],#chatgpt-mermaid-\_r_nq\_ .aggregation{fill:transparent!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ [id$="-lollipopStart"],#chatgpt-mermaid-\_r_nq\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ [id$="-lollipopEnd"],#chatgpt-mermaid-\_r_nq\_ .lollipop{fill:rgb(9, 23, 44)!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_nq\_ .edgeTerminals{font-size:11px;line-height:initial;}#chatgpt-mermaid-\_r_nq\_ .classTitleText{text-anchor:middle;font-size:18px;fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_nq\_ .edgeLabel[data-look="neo"]{background-color:rgb(0, 0, 0);text-align:center;}#chatgpt-mermaid-\_r_nq\_ .edgeLabel[data-look="neo"] p{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_nq\_ .edgeLabel[data-look="neo"] rect{opacity:0.5;background-color:rgb(0, 0, 0);fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_nq\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_nq\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_nq\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_nq\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_nq\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_nq\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_nq\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_nq\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_nq\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_nq\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}WorkspaceFrameworkScientificDefinitions«consumer»ResearchApplication«configuration»ResearchConfiguration«component»EhpSnPublic Python APICLI operationsArtifact lifecycle«component»EhpResearchSubstrate definitionsTask definitionsModel definitionsusesselects definitionsreadsimplements contracts

UML class notation used to show components and dependency direction. This is a logical component view, not a proposed Python class design.

There are two important implications.

First, the workspace is the composition boundary. It selects which concrete scientific definitions are used and supplies configuration that determines which operation should run.

Second, the framework provides generic capabilities that those scientific definitions can use without importing the consuming workspace.

I would initially avoid introducing additional architectural layers such as generic plugin managers, dependency-injection containers, execution engines, and service registries. Some may prove necessary later, but none follows automatically from this component view.

## 4. Define the first vertical slice

Your existing configuration tree already supports a sensible development order:

Scientific workflow roadmap

Data

Tasks

Train

Evaluate

Analyze

Report

The Data stage is selected for design, not marked as implemented or verified.

Data — scientific substrates

Dagflow

First slice

Dungeon

ObsField

Maze-ND

I recommend beginning with Dagflow as the first complete consumer workflow, then extending the same public contract to Dungeon, ObsField, and Maze-ND.

However, we should inspect the other three substrate configurations during the design phase. Otherwise, an interface built exclusively around Dagflow might accidentally encode assumptions that do not hold for externally generated datasets or structured observation fields.

### Proposed initial user workflow

A researcher wants to:

1. Select a Dagflow configuration.
2. Obtain a reproducible generation plan without generating data.
3. Build the planned substrate artifact.
4. Validate that artifact against Dagflow's scientific constraints.
5. Inspect its identity, summary, and structural properties.
6. Reuse the artifact in a later task-building workflow.

This scenario is sufficiently concrete to derive an initial API. It also exposes the important distinctions between operation planning, generation, validation, and inspection.

## 5. UML sequence diagram — proposed interaction

Artifact storageehp_researchehp_snConsumer applicationArtifact storageehp_researchehp_snConsumer application#chatgpt-mermaid-\_r_o3\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_o3\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_o3\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_o3\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_o3\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_o3\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_o3\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_o3\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_o3\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_o3\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_o3\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_o3\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_o3\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_o3\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_o3\_ p{margin:0;}#chatgpt-mermaid-\_r_o3\_ .actor{stroke:rgb(31, 78, 148);fill:rgb(9, 23, 44);stroke-width:1;}#chatgpt-mermaid-\_r_o3\_ rect.actor.outer-path[data-look="neo"]{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_o3\_ rect.note[data-look="neo"]{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_o3\_ text.actor>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_o3\_ .actor-line{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_o3\_ .innerArc{stroke-width:1.5;stroke-dasharray:none;}#chatgpt-mermaid-\_r_o3\_ .messageLine0{stroke-width:1.5;stroke-dasharray:none;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_o3\_ .messageLine1{stroke-width:1.5;stroke-dasharray:2,2;stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_o3\_ [id$="-arrowhead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_o3\_ .sequenceNumber{fill:#505050;}#chatgpt-mermaid-\_r_o3\_ [id$="-sequencenumber"]{fill:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_o3\_ [id$="-crosshead"] path{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_o3\_ .messageText{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_o3\_ .labelBox{stroke:rgba(255, 255, 255, 0.15);fill:rgb(0, 0, 0);filter:none;}#chatgpt-mermaid-\_r_o3\_ .labelText,#chatgpt-mermaid-\_r_o3\_ .labelText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_o3\_ .loopText,#chatgpt-mermaid-\_r_o3\_ .loopText>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_o3\_ .sectionTitle,#chatgpt-mermaid-\_r_o3\_ .sectionTitle>tspan{fill:rgb(237, 237, 237);stroke:none;}#chatgpt-mermaid-\_r_o3\_ .loopLine{stroke-width:2px;stroke-dasharray:2,2;stroke:rgba(255, 255, 255, 0.15);fill:rgba(255, 255, 255, 0.15);}#chatgpt-mermaid-\_r_o3\_ .note{stroke:rgb(58, 132, 63);fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_o3\_ .noteText,#chatgpt-mermaid-\_r_o3\_ .noteText>tspan{fill:rgb(237, 237, 237);stroke:none;font-weight:normal;}#chatgpt-mermaid-\_r_o3\_ .activation0{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_o3\_ .activation1{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_o3\_ .activation2{fill:rgb(48, 48, 48);stroke:hsl(0, 0%, 8.8235294118%);}#chatgpt-mermaid-\_r_o3\_ .actorPopupMenu{position:absolute;}#chatgpt-mermaid-\_r_o3\_ .actorPopupMenuPanel{position:absolute;fill:rgb(9, 23, 44);box-shadow:0px 8px 16px 0px rgba(0,0,0,0.2);filter:drop-shadow(3px 5px 2px rgb(0 0 0 / 0.4));}#chatgpt-mermaid-\_r_o3\_ .actor-man circle,#chatgpt-mermaid-\_r_o3\_ line{fill:rgb(9, 23, 44);stroke-width:2px;}#chatgpt-mermaid-\_r_o3\_ g rect.rect{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_o3\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_o3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_o3\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_o3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_o3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_o3\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_o3\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_o3\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}ResearcherRequest Dagflow generation1plan(configuration)2Resolve scientific definition and validate configuration3Validated scientific declaration4Plan5Display plan6Approve build7build(plan)8Generate Dagflow data9Generated scientific data10Commit artifact and provenance11Artifact reference12Artifact reference13validate(artifact)14Validate scientific properties15Validation findings16Validation result17inspect(artifact)18Inspection result19Present artifact information20Researcher

This diagram deliberately does not define the internal classes performing these operations.

The framework and research interactions express semantic ownership, rather than an implementation-level call sequence that must be followed literally.

There are also some decisions the diagram leaves open:

- Is a plan an immutable, executable object, or a description that is later re-resolved?
- Does building automatically validate before committing an artifact?
- Is inspection purely metadata-oriented, or may it perform expensive scientific computation?
- Does the generated artifact contain data directly, or only a reference to persistent data?

Those questions will affect the public contract and should be settled from consumer requirements.

## 6. Stage 1 — Draft the consumer usage source

We should now translate the sequence into Python source that a researcher would actually want to write.

The following is a candidate consumer interface, not an existing API and not an authorized framework implementation.

`examples/data/build_dagflow.py` — proposed consumer source

```
from pathlib import Pathfrom ehp_sn import DataOperationsdef main() -> None:    data = DataOperations()    configuration = Path(        "config/data/dagflow/constructive-sparse.toml"    )    # Examine the operation before generating data.    plan = data.plan(configuration)    print(plan)    # Build the requested substrate.    artifact = data.build(plan)    print(f"Artifact: {artifact.id}")    # Validate the resulting scientific artifact.    validation = data.validate(artifact)    if not validation.valid:        raise RuntimeError(validation.findings)    # Inspect the generated result.    inspection = data.inspect(artifact)    print(inspection.summary)if __name__ == "__main__":    main()
```

This example demonstrates the intended experience without requiring internal knowledge of a resource resolver, repository, substrate builder, transaction manager, or scientific generation protocol.

It also exposes several assumptions that we should challenge before accepting this API.

First, `DataOperations()` without arguments may be insufficient. The framework needs some way to discover definitions, locate resources, and determine artifact destinations. Those dependencies could come from a workspace, configuration, explicit constructor arguments, or a combination. We should not assume an implicit global registry.

Second, `build(plan)` imposes a particular relationship between planning and execution. This is desirable if a plan is a stable, verifiable execution declaration. Otherwise, it could accidentally conceal changes in dependencies between planning and building.

Third, `validate(artifact)` must distinguish scientific invalidity from operational failure. A disconnected graph that violates a declared topology constraint is not equivalent to a corrupted artifact, missing file, or unavailable dependency.

Fourth, a successful `build` followed by failed validation raises an artifact lifecycle question. Should invalid artifacts remain committed and addressable? Or is successful scientific validation a condition of committing them?

These are public semantics. They should be resolved before Stage 2.

## 7. Review the configuration architecture

Your current structure separates data configurations and external resource configurations:

```
config/
├── data/
│   ├── dagflow/
│   ├── dungeon/
│   ├── obsfield/
│   └── maze-nd/
└── resources/
    ├── dungeongen/
    └── flaitenberger/
```

That separation is useful, but it does not yet determine how configuration responsibility should be distributed.

I propose examining three conceptual layers.

| Layer                              | Owns                                                         | Example                                                 |
| ---------------------------------- | ------------------------------------------------------------ | ------------------------------------------------------- |
| Scientific substrate configuration | What is scientifically generated and which constraints apply | Graph topology, node count, generation protocol         |
| Resource binding                   | Which external or procedural source is used                  | Dungeon generator selection, Maze-ND dataset snapshot   |
| Operation configuration            | How a particular build is performed                          | Output location, overwrite behavior, operational limits |

The distinction matters because these concerns are not interchangeable.

For example, a scientific requirement that generated graphs contain 64 nodes belongs to the Dagflow definition. The choice of a specific external dataset snapshot belongs to resource binding. The destination folder is an operational concern.

A particularly important unresolved question is whether record count and random seed belong to a scientific generation specification or an execution request. There is no universal answer. It depends on whether the generated artifact's identity represents an exact dataset or a reusable generator specification.

Similarly, train/validation/test splits should not automatically belong to substrate configuration. If the substrate is task-neutral and splits reflect downstream evaluation methodology, the task corpus or experiment should own them. If the substrate itself is a benchmark dataset with authoritative partitions, preserving those partitions may be essential.

## 8. Architectural alternatives

There are three plausible public-interface approaches.

| Approach                                             | Advantages                                                      | Main risk                                                        |
| ---------------------------------------------------- | --------------------------------------------------------------- | ---------------------------------------------------------------- |
| Explicit `DataOperations` object                     | Clear operational entry point; easy to extend across operations | Requires definition and configuration context                    |
| Top-level functions such as `plan_data()`            | Small, direct API with little ceremony                          | Context may become fragmented across function arguments          |
| Unified workspace object such as `ResearchWorkspace` | Can centralize discovery, resources, and persistence context    | Could become a large abstraction containing unrelated operations |

At this point, I favor the explicit operations API, provisionally, because it aligns with your research workflow while keeping application code understandable.

I would not commit to the exact name `DataOperations`, its constructor, or the result types until the four substrates have been compared.

### A potential architectural trap

It would be easy to start defining:

```
DataOperations
    ResourceResolver
    DefinitionRegistry
    ExecutionPlanner
    ArtifactRepository
    ValidationCoordinator
    InspectionService
```

But doing so now would reverse the usage-first process.

The consumer does not require those six internal components. It requires correct planning, building, validation, and inspection behavior. We can decide whether separate internals are justified when implementing that contract.

## 9. What I recommend accepting now

I would provisionally retain these decisions:

- `ehp_sn` owns generic public workflow contracts.
- `ehp_research` owns concrete scientific definitions and scientific validity.
- Workspace configurations select scientific behavior and bind resources.
- Python and CLI must expose equivalent operation semantics, without necessarily having identical argument structures.
- Dagflow is the first implementation candidate; the other substrates constrain API design.
- Planning, building, validation, and inspection are distinct observable operations.

I would leave these open until we have reviewed actual consumer scenarios:

- How framework context and dependencies are constructed.
- What constitutes a build plan.
- When artifact identity is determined.
- Which validation levels exist.
- How invalid generation attempts and invalid artifacts are handled.
- Whether `inspect` produces scientific figures, metadata, or both.
- How exactly a researcher binds a resource configuration to a substrate configuration.

## 10. Stage 1 verification

Stage 1 design gate

3 / 7 covered

Consumer can select a configuration

Planning and building workflows represented

Validation and inspection represented

Framework imports and construction finalized

Resource binding and configuration ownership resolved

Artifact identity and failure semantics resolved

All four substrate workflows examined

Coverage of the proposed usage design, not an implementation test result.

## Recommended next design step

Before proceeding to framework public API declarations, I recommend focusing on one fundamental question:

What should a researcher have to provide to generate a Dagflow substrate, and how should that differ from generating Dungeon, ObsField, or Maze-ND?

We should examine the eight actual TOML configurations and the two resource configurations, identify their common and substrate-specific requirements, and then revise the consumer-side Python usage to represent all four cases.

That will give us concrete evidence about whether a single uniform `DataOperations` interface is appropriate—and which differences belong in scientific configuration rather than framework infrastructure.

We should remain in Stage 1 until that consumer interface is sufficiently justified.
