/**
 * Failure Analyzer — dynamic Jenkins fetching + 7-point analysis display.
 */

import { useState, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import Icon from '../../components/Icon';
import { analyzeLog, analyzeJenkinsBuild, getDemoLogs, getJobs, getBuilds } from '../../utils/api';

export default function AnalyzerPage() {
  const [mode, setMode] = useState('paste');
  const [logText, setLogText] = useState('');
  
  // Jenkins Mode State
  const [jobs, setJobs] = useState([]);
  const [builds, setBuilds] = useState([]);
  const [selectedJob, setSelectedJob] = useState('');
  const [selectedBuild, setSelectedBuild] = useState('');
  
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Load jobs on mount
  useEffect(() => {
    const fetchJobs = async () => {
      try {
        const res = await getJobs();
        setJobs(res.data.jobs || []);
        if (res.data.jobs?.length > 0) {
          setSelectedJob(res.data.jobs[0].name);
        }
      } catch (err) {
        console.error('Failed to fetch jobs:', err);
      }
    };
    fetchJobs();
  }, []);

  // Load builds when job changes
  useEffect(() => {
    if (!selectedJob) return;
    const fetchBuilds = async () => {
      try {
        const res = await getBuilds(selectedJob, 20);
        // Filter for failures/unstable if we want to be smart, or show all
        const failedBuilds = res.data.builds.filter(b => b.status === 'FAILURE' || b.status === 'UNSTABLE');
        setBuilds(failedBuilds.length > 0 ? failedBuilds : res.data.builds);
        
        if (res.data.builds.length > 0) {
          const defaultBuild = failedBuilds.length > 0 ? failedBuilds[0].number : res.data.builds[0].number;
          setSelectedBuild(defaultBuild.toString());
        } else {
          setSelectedBuild('');
        }
      } catch (err) {
        console.error('Failed to fetch builds:', err);
      }
    };
    fetchBuilds();
  }, [selectedJob]);

  const handleAnalyze = async () => {
    setLoading(true); setError(null); setResult(null);
    try {
      let res;
      if (mode === 'paste') {
        if (!logText.trim()) return;
        res = await analyzeLog(logText, 'manual-paste', 0);
      } else {
        if (!selectedJob || !selectedBuild) return;
        res = await analyzeJenkinsBuild(selectedJob, parseInt(selectedBuild));
      }
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally { setLoading(false); }
  };

  const loadDemoLog = async () => {
    setMode('paste');
    try {
      const res = await getDemoLogs();
      setLogText(res.data.failure_log);
    } catch {
      setLogText(`Started by user admin\nBuilding in workspace /var/jenkins_home/workspace/backend-api\n+ python -m pytest tests/ -v\nFAILED tests/test_users.py::test_update_user - assert 422 == 200\nFAILED tests/test_users.py::test_delete_user - assert 500 == 404\n2 failed, 5 passed in 3.21s\nERROR: Build failed\nFinished: FAILURE`);
    }
  };

  const severityClass = {
    CRITICAL: 'severity-critical', HIGH: 'severity-critical',
    MEDIUM: 'severity-warning', LOW: 'severity-info',
  };

  const analysis = result?.analysis;

  return (
    <div className="analyzer-layout fade-in">
      {/* Input Panel */}
      <div className="analyzer-input">
        <div className="card" style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
          <div className="card-header">
            <h3 className="card-title"><Icon name="terminal" /> Build Log</h3>
            <button className="btn btn-sm btn-ghost" onClick={loadDemoLog}>Load Demo Log</button>
          </div>

          <div className="analyzer-tabs">
            <button className={`analyzer-tab ${mode === 'paste' ? 'active' : ''}`} onClick={() => setMode('paste')}>
              Paste Log
            </button>
            <button className={`analyzer-tab ${mode === 'jenkins' ? 'active' : ''}`} onClick={() => setMode('jenkins')}>
              From Jenkins
            </button>
          </div>

          {mode === 'paste' ? (
            <textarea 
              className="textarea" 
              style={{ flex: 1, minHeight: '280px' }} 
              placeholder="Paste your Jenkins build log here..." 
              value={logText} 
              onChange={(e) => setLogText(e.target.value)} 
            />
          ) : (
            <div style={{ flex: 1 }}>
              <div className="form-group" style={{ marginBottom: '20px' }}>
                <label className="form-label">Select Jenkins Job</label>
                <select 
                  className="select" 
                  value={selectedJob} 
                  onChange={(e) => setSelectedJob(e.target.value)}
                  disabled={jobs.length === 0}
                >
                  {jobs.length === 0 && <option value="">Loading jobs...</option>}
                  {jobs.map(j => <option key={j.name} value={j.name}>{j.name}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Select Failed Build</label>
                <select 
                  className="select" 
                  value={selectedBuild} 
                  onChange={(e) => setSelectedBuild(e.target.value)}
                  disabled={builds.length === 0}
                >
                  {builds.length === 0 && <option value="">No builds found</option>}
                  {builds.map(b => (
                    <option key={b.number} value={b.number}>
                      #{b.number} — {b.status}
                    </option>
                  ))}
                </select>
              </div>
              <div style={{ marginTop: '20px', padding: '12px', background: 'var(--bg-2)', borderRadius: 'var(--r)', border: '1px solid var(--border)' }}>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-3)', display: 'flex', alignItems: 'flex-start', gap: '8px' }}>
                  <Icon name="info" />
                  <span>OpsDrishti will fetch the raw console output directly from Jenkins via the API and analyze it for root causes.</span>
                </div>
              </div>
            </div>
          )}

          <button 
            className="btn btn-primary btn-lg" 
            style={{ marginTop: '14px', width: '100%' }} 
            onClick={handleAnalyze} 
            disabled={loading || (mode === 'paste' && !logText.trim()) || (mode === 'jenkins' && (!selectedJob || !selectedBuild))}
          >
            {loading ? <><div className="typing-indicator"><span /><span /><span /></div></> : 'Analyze Failure'}
          </button>
        </div>
      </div>

      {/* Results Panel */}
      <div className="analyzer-result">
        <div className="card" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'auto' }}>
          <div className="card-header">
            <h3 className="card-title"><Icon name="analyzer" /> Analysis Report</h3>
            {analysis && <span style={{ fontSize: '0.72rem', color: 'var(--text-4)', fontFamily: 'var(--mono)' }}>{Math.round(analysis.confidence * 100)}% confidence</span>}
          </div>

          {error && <div className="severity-indicator severity-critical">{error}</div>}

          {!result && !error && !loading && (
            <div className="empty-state" style={{ flex: 1 }}>
              <div className="empty-state-icon"><Icon name="layers" /></div>
              <div className="empty-state-title">Select a log & click Analyze</div>
              <div className="empty-state-description">OpsDrishti will provide a 7-point failure diagnosis with root cause, fix, and preventive measures.</div>
            </div>
          )}

          {loading && (
            <div className="empty-state" style={{ flex: 1 }}>
              <div className="typing-indicator" style={{ transform: 'scale(1.5)', marginBottom: '16px' }}><span /><span /><span /></div>
              <div className="empty-state-title">Analyzing...</div>
              <div className="empty-state-description">Parsing log structure, identifying errors, generating recommendations.</div>
            </div>
          )}

          {analysis && (
            <div style={{ overflow: 'auto', flex: 1, display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div className={`severity-indicator ${severityClass[analysis.severity] || 'severity-info'}`}>
                <Icon name="alert" /> {analysis.severity}
              </div>

              <Section num="1" title="Error Summary" content={analysis.error_summary} />
              <Section num="2" title="Failed Stage"><span className="badge badge-error"><span className="badge-dot" />{analysis.failed_stage}</span></Section>
              <Section num="3" title="Root Cause">
                <div style={{ padding: '12px', background: 'var(--bg-2)', borderRadius: 'var(--r)', border: '1px solid var(--border)' }}>
                  <ReactMarkdown>{analysis.root_cause}</ReactMarkdown>
                </div>
              </Section>
              <Section num="4" title="Suggested Fix">
                <div style={{ padding: '12px', background: 'var(--blue-dim)', borderRadius: 'var(--r)', border: '1px solid rgba(59,130,246,0.15)' }}>
                  <ReactMarkdown>{analysis.suggested_fix}</ReactMarkdown>
                </div>
              </Section>
              <Section num="5" title="Related File">
                <code style={{ padding: '4px 10px', background: 'var(--bg-2)', borderRadius: '4px', fontSize: '0.82rem', color: 'var(--violet)', fontFamily: 'var(--mono)' }}>
                  {analysis.related_file}
                </code>
              </Section>
              <Section num="6" title="Preventive Measure">
                <div style={{ padding: '12px', background: 'var(--emerald-dim)', borderRadius: 'var(--r)', border: '1px solid rgba(16,185,129,0.15)' }}>
                  <ReactMarkdown>{analysis.preventive_measure}</ReactMarkdown>
                </div>
              </Section>

              {analysis.affected_components?.length > 0 && (
                <Section num="7" title="Affected Components">
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                    {analysis.affected_components.map((c, i) => <span key={i} className="badge badge-info">{c}</span>)}
                  </div>
                </Section>
              )}

              <div style={{ paddingTop: '8px', borderTop: '1px solid var(--border)', fontSize: '0.72rem', color: 'var(--text-4)' }}>
                Type: <span style={{ color: 'var(--text-2)', textTransform: 'capitalize' }}>{analysis.failure_type}</span>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function Section({ num, title, content, children }) {
  return (
    <div>
      <h4 style={{ marginBottom: '6px', fontSize: '0.82rem', color: 'var(--text-2)', fontWeight: 500 }}>
        <span style={{ color: 'var(--text-4)', fontFamily: 'var(--mono)', marginRight: '6px' }}>{num}.</span>{title}
      </h4>
      {children || <p style={{ fontSize: '0.88rem', color: 'var(--text-1)' }}>{content}</p>}
    </div>
  );
}
