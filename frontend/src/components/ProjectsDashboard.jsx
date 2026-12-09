import { useCallback, useEffect, useState } from "react";

const STATUS = { draft:"Draft", in_production:"In production", completed:"Completed", archived:"Archived" };
const MODULES = [
  ["01","Story & chapters","Organise the source story into chapters and scenes."],
  ["02","Characters","Define character identity, appearance and references."],
  ["03","Shot planning","Turn scenes into cinematic shots and camera directions."],
  ["04","Voices & dialogue","Plan narration, character dialogue and voice assets."],
  ["05","Assets & generation","Manage image, video and audio generation."],
  ["06","Final cut","Review sequences and assemble the finished production."]
];
const dateLabel = value => value ? new Intl.DateTimeFormat(undefined,{day:"numeric",month:"short",year:"numeric"}).format(new Date(value)) : "—";

function CreateProjectModal({onClose,onCreate,saving,error}) {
  const [title,setTitle]=useState("");
  const [description,setDescription]=useState("");
  return <div className="modal-backdrop" onMouseDown={e=>{if(e.target===e.currentTarget)onClose();}}>
    <form className="project-modal" onSubmit={e=>{e.preventDefault();if(title.trim())onCreate({title:title.trim(),description:description.trim()||null});}}>
      <div className="modal-heading"><div><span className="eyebrow">NEW WORKSPACE</span><h2>Create a project</h2></div><button className="icon-button" type="button" onClick={onClose} aria-label="Close">×</button></div>
      <label className="field-label" htmlFor="project-title">Project name</label>
      <input id="project-title" autoFocus maxLength={200} placeholder="e.g. The Ashen Crown" value={title} onChange={e=>setTitle(e.target.value)} required/>
      <label className="field-label" htmlFor="project-description">Description <span>Optional</span></label>
      <textarea id="project-description" rows={3} placeholder="A short note about this production…" value={description} onChange={e=>setDescription(e.target.value)}/>
      {error&&<p className="inline-error">{error}</p>}
      <div className="modal-actions"><button className="button button-quiet" type="button" onClick={onClose}>Cancel</button><button className="button button-primary" type="submit" disabled={!title.trim()||saving}>{saving?"Creating…":"Create project"}</button></div>
    </form>
  </div>;
}

function ProjectCard({project,onOpen}) {
  return <button className="project-card" onClick={()=>onOpen(project)}>
    <div className="project-art"><div className="art-orbit"/><div className="art-orbit orbit-two"/><span className="art-monogram">{project.title.trim().charAt(0).toUpperCase()}</span><span className="art-caption">CINEMATIC PRODUCTION</span></div>
    <div className="project-card-body"><div className="project-card-title-row"><h3>{project.title}</h3><span className={`status-pill status-${project.status}`}>{STATUS[project.status]||project.status}</span></div>
      <p className="project-description">{project.description||"No description yet."}</p>
      <div className="project-card-footer"><span>Updated {dateLabel(project.updated_at)}</span><span className="open-project">Open project ↗</span></div>
    </div>
  </button>;
}

function ProjectWorkspace({project,onBack}) {
  return <main className="workspace-main">
    <button className="back-link" onClick={onBack}>← All projects</button>
    <div className="workspace-heading"><div><span className="eyebrow">PROJECT WORKSPACE</span><h1>{project.title}</h1><p>{project.description||"Your production workspace is ready for its next stage."}</p></div><span className={`status-pill status-${project.status}`}>{STATUS[project.status]||project.status}</span></div>
    <section className="workspace-section"><div className="section-heading"><div><span className="eyebrow">PRODUCTION PIPELINE</span><h2>Build your story world</h2></div><span className="section-note">Saved in PostgreSQL</span></div>
      <div className="pipeline-grid">{MODULES.map(([n,title,desc])=><article className="pipeline-card" key={n}><span className="pipeline-number">{n}</span><h3>{title}</h3><p>{desc}</p><span className="pipeline-coming">Planned module</span></article>)}</div>
    </section>
  </main>;
}

export default function ProjectsDashboard({onOpenLegacyGenerator}) {
  const [projects,setProjects]=useState([]);
  const [loading,setLoading]=useState(true);
  const [loadError,setLoadError]=useState("");
  const [showCreate,setShowCreate]=useState(false);
  const [saving,setSaving]=useState(false);
  const [createError,setCreateError]=useState("");
  const [selected,setSelected]=useState(null);

  const loadProjects=useCallback(async()=>{
    setLoading(true);setLoadError("");
    try{const response=await fetch("/api/projects");if(!response.ok)throw new Error(`Could not load projects (${response.status}).`);setProjects(await response.json());}
    catch(error){setLoadError(error.message||"Could not connect to the Cinematic Studio API.");}
    finally{setLoading(false);}
  },[]);
  useEffect(()=>{loadProjects();},[loadProjects]);

  async function createProject(payload){
    setSaving(true);setCreateError("");
    try{const response=await fetch("/api/projects",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});const data=await response.json().catch(()=>({}));if(!response.ok)throw new Error(data.detail||`Could not create project (${response.status}).`);setProjects(current=>[data,...current]);setShowCreate(false);setSelected(data);}
    catch(error){setCreateError(error.message||"Project could not be created.");}
    finally{setSaving(false);}
  }

  return <div className="studio-shell">
    <aside className="studio-sidebar">
      <a className="brand-lockup" href="/" aria-label="Cinematic Studio home"><span className="brand-mark">C</span><span><strong>CINEMATIC</strong><small>STUDIO</small></span></a>
      <div className="sidebar-label">WORKSPACE</div>
      <button className={`nav-item ${!selected?"active":""}`} onClick={()=>setSelected(null)}><span className="nav-icon">▦</span>Projects</button>
      <div className="sidebar-divider"/>
      <div className="sidebar-label">TOOLS</div>
      <button className="nav-item" onClick={onOpenLegacyGenerator}><span className="nav-icon">✧</span>Legacy story generator</button>
      <div className="sidebar-bottom"><span className="connection-dot"/><span>Workspace connected</span><small>API · PostgreSQL</small></div>
    </aside>
    <div className="studio-content">
      <header className="topbar"><div className="breadcrumb">Studio <span>/</span> {selected?selected.title:"Projects"}</div><div className="topbar-right"><span className="topbar-indicator"/>Production workspace</div></header>
      {selected?<ProjectWorkspace project={selected} onBack={()=>setSelected(null)}/>:<main className="dashboard-main">
        <section className="dashboard-hero"><div><span className="eyebrow">YOUR CREATIVE WORKSPACE</span><h1>Stories become <em>cinema.</em></h1><p>Plan your story world, shape every scene, and bring your production together.</p></div><button className="button button-primary create-button" onClick={()=>{setCreateError("");setShowCreate(true);}}><span>＋</span>New project</button></section>
        <section className="projects-section"><div className="section-heading"><div><span className="eyebrow">LIBRARY</span><h2>Your projects</h2></div><span className="project-count">{projects.length} {projects.length===1?"project":"projects"}</span></div>
          {loading?<div className="state-panel"><span className="loading-spinner"/>Loading your projects…</div>:
          loadError?<div className="state-panel state-error"><strong>Couldn’t reach your project library</strong><p>{loadError}</p><p className="state-help">Check that the FastAPI backend is running on port 8001.</p><button className="button button-quiet" onClick={loadProjects}>Try again</button></div>:
          projects.length===0?<div className="empty-state"><div className="empty-art"><span>✦</span><i/><b/></div><h3>Your next production starts here.</h3><p>Create a project to begin organising its story, characters, scenes and cinematic assets.</p><button className="button button-primary" onClick={()=>setShowCreate(true)}>Create your first project</button></div>:
          <div className="project-grid">{projects.map(project=><ProjectCard key={project.id} project={project} onOpen={setSelected}/>)}<button className="new-project-card" onClick={()=>setShowCreate(true)}><span>＋</span><strong>Create another project</strong></button></div>}
        </section>
      </main>}
    </div>
    {showCreate&&<CreateProjectModal onClose={()=>setShowCreate(false)} onCreate={createProject} saving={saving} error={createError}/>}
  </div>;
}
