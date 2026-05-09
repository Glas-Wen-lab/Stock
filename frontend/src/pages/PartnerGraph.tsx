import { useState, useEffect, useCallback, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import ForceGraph2D from 'react-force-graph-2d';
import { api } from '../lib/api';
import type { PartnerGraph as PGType } from '../lib/types';
import { RELATION_COLORS, SECTOR_COLORS } from '../lib/types';

export default function PartnerGraph() {
  const [graphData, setGraphData] = useState<{ nodes: any[]; links: any[] }>({ nodes: [], links: [] });
  const [loading, setLoading] = useState(true);
  const [hovered, setHovered] = useState<any>(null);
  const [selectedType, setSelectedType] = useState<string>('all');
  const navigate = useNavigate();
  const fgRef = useRef<any>();

  useEffect(() => {
    async function load() {
      try {
        const data: PGType = await api.partners.graph();
        const nodes = data.nodes.map(n => ({
          id: n.id,
          name: n.name,
          ticker: n.ticker,
          sector: n.sector,
          val: Math.max(Math.log10(n.market_cap || 1e9) - 8, 1) * 3,
          color: SECTOR_COLORS[n.sector] || '#6B7280',
        }));
        const links = data.edges.map(e => ({
          source: e.src_company_id,
          target: e.dst_company_id,
          type: e.relation_type,
          confidence: e.confidence,
          evidence: e.evidence_text,
          color: RELATION_COLORS[e.relation_type] || '#6B7280',
        }));
        setGraphData({ nodes, links });
      } catch (e) { console.error(e); }
      setLoading(false);
    }
    load();
  }, []);

  const filteredData = selectedType === 'all' ? graphData : {
    nodes: graphData.nodes,
    links: graphData.links.filter(l => l.type === selectedType),
  };

  const nodeCanvasObject = useCallback((node: any, ctx: CanvasRenderingContext2D, globalScale: number) => {
    const size = node.val || 4;
    const isHovered = hovered?.id === node.id;

    // Glow
    if (isHovered) {
      ctx.beginPath();
      ctx.arc(node.x, node.y, size + 4, 0, 2 * Math.PI);
      ctx.fillStyle = `${node.color}30`;
      ctx.fill();
    }

    // Circle
    ctx.beginPath();
    ctx.arc(node.x, node.y, size, 0, 2 * Math.PI);
    ctx.fillStyle = isHovered ? node.color : `${node.color}CC`;
    ctx.fill();
    ctx.strokeStyle = node.color;
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Label
    const label = node.ticker || node.id;
    const fontSize = Math.max(10 / globalScale, 3);
    ctx.font = `600 ${fontSize}px Inter`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#F3F4F6';
    ctx.fillText(label, node.x, node.y + size + fontSize + 1);
  }, [hovered]);

  const linkCanvasObject = useCallback((link: any, ctx: CanvasRenderingContext2D) => {
    const start = link.source;
    const end = link.target;
    if (!start.x || !end.x) return;
    ctx.beginPath();
    ctx.moveTo(start.x, start.y);
    ctx.lineTo(end.x, end.y);
    ctx.strokeStyle = `${link.color}60`;
    ctx.lineWidth = link.confidence * 2;
    ctx.stroke();
  }, []);

  const relationTypes = [...new Set(graphData.links.map(l => l.type))];

  if (loading) return (
    <div className="fade-in">
      <div className="loading-skeleton" style={{ width: '100%', height: 500, borderRadius: 14 }} />
    </div>
  );

  return (
    <div className="fade-in">
      <div className="flex items-center justify-between mb-4">
        <h2 style={{ fontSize: 20, fontWeight: 700 }}>Partner Relationship Graph</h2>
        <div className="flex gap-2">
          <button className={`btn btn-sm ${selectedType === 'all' ? 'btn-primary' : ''}`} onClick={() => setSelectedType('all')}>All</button>
          {relationTypes.map(t => (
            <button key={t} className={`btn btn-sm ${selectedType === t ? 'btn-primary' : ''}`}
                    onClick={() => setSelectedType(t)}
                    style={selectedType !== t ? { borderColor: `${RELATION_COLORS[t]}40`, color: RELATION_COLORS[t] } : {}}>
              {t}
            </button>
          ))}
        </div>
      </div>

      <div className="card" style={{ overflow: 'hidden' }}>
        <div style={{ position: 'relative', height: 550 }}>
          <ForceGraph2D
            ref={fgRef}
            graphData={filteredData}
            nodeCanvasObject={nodeCanvasObject}
            linkCanvasObject={linkCanvasObject}
            nodeRelSize={4}
            onNodeHover={(node: any) => setHovered(node)}
            onNodeClick={(node: any) => navigate(`/company/${node.id}`)}
            cooldownTicks={100}
            linkDirectionalArrowLength={4}
            linkDirectionalArrowRelPos={0.8}
            backgroundColor="transparent"
            width={typeof window !== 'undefined' ? window.innerWidth - 300 : 800}
            height={550}
          />
          {/* Tooltip */}
          {hovered && (
            <div style={{
              position: 'absolute', top: 16, left: 16,
              background: 'var(--bg-card)', border: '1px solid var(--border)',
              borderRadius: 'var(--radius-md)', padding: '10px 14px',
              backdropFilter: 'blur(12px)', fontSize: 12, maxWidth: 250,
            }}>
              <strong className="text-mono">{hovered.ticker}</strong>
              <span className="text-secondary" style={{ marginLeft: 6 }}>{hovered.name}</span>
              <div className="mt-2">
                <span className="badge" style={{ background: `${hovered.color}20`, color: hovered.color, border: `1px solid ${hovered.color}40` }}>
                  {hovered.sector}
                </span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Legend */}
      <div className="card mt-4">
        <div className="card-header"><h3>Sector Legend</h3></div>
        <div className="card-body flex gap-4" style={{ flexWrap: 'wrap' }}>
          {Object.entries(SECTOR_COLORS).map(([sector, color]) => (
            <div key={sector} className="flex items-center gap-2">
              <div style={{ width: 10, height: 10, borderRadius: '50%', background: color }} />
              <span className="text-sm">{sector}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
