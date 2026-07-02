/**
 * Generator — clean, no emojis, professional form-based UI.
 */

import { useState } from 'react';
import Icon from '../../components/Icon';
import CodeBlock from '../../components/CodeBlock';
import { generateJenkinsfile, generateDockerfile } from '../../utils/api';

const PROJECT_TYPES = ['nodejs', 'python', 'java', 'go', 'react', 'nextjs', 'rust', 'dotnet'];
const DEPLOY_TARGETS = ['docker', 'kubernetes', 'ecs', 'ec2', 'lambda', 's3'];

export default function GeneratorPage() {
  const [genType, setGenType] = useState('jenkinsfile');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const [jfConfig, setJfConfig] = useState({
    project_type: 'nodejs', build_steps: '', deployment_target: 'docker',
    include_tests: true, include_linting: true, docker_registry: '', additional_notes: '',
  });

  const [dfConfig, setDfConfig] = useState({
    project_type: 'nodejs', base_image: '', port: 3000,
    multi_stage: true, production: true, additional_notes: '',
  });

  const handleGenerate = async () => {
    setLoading(true); setError(null); setResult(null);
    try {
      const res = genType === 'jenkinsfile'
        ? await generateJenkinsfile(jfConfig)
        : await generateDockerfile(dfConfig);
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally { setLoading(false); }
  };

  const handleDownload = () => {
    if (!result) return;
    const blob = new Blob([result.content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = genType === 'jenkinsfile' ? 'Jenkinsfile' : 'Dockerfile';
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="generator-layout fade-in">
      {/* Config Panel */}
      <div>
        <div className="card">
          <div className="card-header">
            <h3 className="card-title"><Icon name="generator" /> Configuration</h3>
          </div>

          <div className="toggle-group" style={{ marginBottom: '20px' }}>
            <button className={`toggle-option ${genType === 'jenkinsfile' ? 'active' : ''}`} onClick={() => setGenType('jenkinsfile')}>Jenkinsfile</button>
            <button className={`toggle-option ${genType === 'dockerfile' ? 'active' : ''}`} onClick={() => setGenType('dockerfile')}>Dockerfile</button>
          </div>

          {genType === 'jenkinsfile' ? (
            <>
              <div className="form-group"><label className="form-label">Project Type</label><select className="select" value={jfConfig.project_type} onChange={(e) => setJfConfig({...jfConfig, project_type: e.target.value})}>{PROJECT_TYPES.map(t => <option key={t} value={t}>{t}</option>)}</select></div>
              <div className="form-group"><label className="form-label">Deployment Target</label><select className="select" value={jfConfig.deployment_target} onChange={(e) => setJfConfig({...jfConfig, deployment_target: e.target.value})}>{DEPLOY_TARGETS.map(t => <option key={t} value={t}>{t}</option>)}</select></div>
              <div className="form-group"><label className="form-label">Docker Registry (optional)</label><input className="input" placeholder="e.g., your-account.dkr.ecr.us-east-1.amazonaws.com" value={jfConfig.docker_registry} onChange={(e) => setJfConfig({...jfConfig, docker_registry: e.target.value})} /></div>
              <div className="form-group"><label className="form-label">Custom Build Steps (optional)</label><textarea className="textarea" style={{ minHeight: '70px' }} placeholder="Describe any custom steps..." value={jfConfig.build_steps} onChange={(e) => setJfConfig({...jfConfig, build_steps: e.target.value})} /></div>
              <div style={{ display: 'flex', gap: '20px', marginBottom: '16px' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', cursor: 'pointer', fontSize: '0.82rem', color: 'var(--text-2)' }}>
                  <input type="checkbox" checked={jfConfig.include_tests} onChange={(e) => setJfConfig({...jfConfig, include_tests: e.target.checked})} style={{ accentColor: 'var(--accent)' }} /> Tests
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', cursor: 'pointer', fontSize: '0.82rem', color: 'var(--text-2)' }}>
                  <input type="checkbox" checked={jfConfig.include_linting} onChange={(e) => setJfConfig({...jfConfig, include_linting: e.target.checked})} style={{ accentColor: 'var(--accent)' }} /> Linting
                </label>
              </div>
            </>
          ) : (
            <>
              <div className="form-group"><label className="form-label">Project Type</label><select className="select" value={dfConfig.project_type} onChange={(e) => setDfConfig({...dfConfig, project_type: e.target.value})}>{PROJECT_TYPES.map(t => <option key={t} value={t}>{t}</option>)}</select></div>
              <div className="form-group"><label className="form-label">Base Image (optional)</label><input className="input" placeholder="e.g., node:20-alpine" value={dfConfig.base_image} onChange={(e) => setDfConfig({...dfConfig, base_image: e.target.value})} /></div>
              <div className="form-group"><label className="form-label">Port</label><input className="input" type="number" value={dfConfig.port} onChange={(e) => setDfConfig({...dfConfig, port: parseInt(e.target.value)})} /></div>
              <div style={{ display: 'flex', gap: '20px', marginBottom: '16px' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', cursor: 'pointer', fontSize: '0.82rem', color: 'var(--text-2)' }}>
                  <input type="checkbox" checked={dfConfig.multi_stage} onChange={(e) => setDfConfig({...dfConfig, multi_stage: e.target.checked})} style={{ accentColor: 'var(--accent)' }} /> Multi-stage
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', cursor: 'pointer', fontSize: '0.82rem', color: 'var(--text-2)' }}>
                  <input type="checkbox" checked={dfConfig.production} onChange={(e) => setDfConfig({...dfConfig, production: e.target.checked})} style={{ accentColor: 'var(--accent)' }} /> Production
                </label>
              </div>
            </>
          )}

          <div className="form-group"><label className="form-label">Notes (optional)</label><textarea className="textarea" style={{ minHeight: '50px' }} placeholder="Any special requirements..." value={genType === 'jenkinsfile' ? jfConfig.additional_notes : dfConfig.additional_notes} onChange={(e) => { if (genType === 'jenkinsfile') setJfConfig({...jfConfig, additional_notes: e.target.value}); else setDfConfig({...dfConfig, additional_notes: e.target.value}); }} /></div>

          {error && <div className="severity-indicator severity-critical" style={{ marginBottom: '12px' }}>{error}</div>}

          <button className="btn btn-primary btn-lg" style={{ width: '100%' }} onClick={handleGenerate} disabled={loading}>
            {loading ? <div className="typing-indicator"><span /><span /><span /></div> : `Generate ${genType === 'jenkinsfile' ? 'Jenkinsfile' : 'Dockerfile'}`}
          </button>
        </div>
      </div>

      {/* Preview Panel */}
      <div className="generator-preview">
        <div className="generator-preview-header">
          <span style={{ fontWeight: 500, color: 'var(--text-1)', fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Icon name="file" /> {result ? (genType === 'jenkinsfile' ? 'Jenkinsfile' : 'Dockerfile') : 'Preview'}
          </span>
          {result && (
            <div style={{ display: 'flex', gap: '6px' }}>
              <button className="btn btn-sm btn-ghost" onClick={handleDownload}><Icon name="download" /> Download</button>
              <button className="btn btn-sm btn-ghost" onClick={() => navigator.clipboard.writeText(result.content)}><Icon name="copy" /> Copy</button>
            </div>
          )}
        </div>

        <div className="generator-preview-content">
          {!result && !loading && (
            <div className="empty-state" style={{ height: '100%' }}>
              <div className="empty-state-icon"><Icon name="file" /></div>
              <div className="empty-state-title">Configure & Generate</div>
              <div className="empty-state-description">Set your options and click Generate to create a production-ready config file.</div>
            </div>
          )}
          {loading && (
            <div className="empty-state" style={{ height: '100%' }}>
              <div className="typing-indicator" style={{ transform: 'scale(1.5)', marginBottom: '16px' }}><span /><span /><span /></div>
              <div className="empty-state-title">Generating...</div>
            </div>
          )}
          {result && (
            <div>
              <CodeBlock code={result.content} language={genType === 'jenkinsfile' ? 'groovy' : 'dockerfile'} showHeader={false} />
              {result.explanation && (
                <div style={{ padding: '16px', borderTop: '1px solid var(--glass-border)' }}>
                  <h4 style={{ marginBottom: '8px', fontSize: '0.82rem' }}>Explanation</h4>
                  <p style={{ fontSize: '0.82rem', lineHeight: 1.7, color: 'var(--text-2)' }}>{result.explanation}</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
