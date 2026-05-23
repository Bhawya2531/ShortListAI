/**
 * CulturalDNACard.tsx
 *
 * Drop into: frontend/src/components/feedback/CulturalDNACard.tsx
 *
 * Usage inside the candidate detail modal (after SkillMatchVisualization):
 *
 *   {culturalDNA && (
 *     <CulturalDNACard data={culturalDNA} candidateName={candidate.full_name} />
 *   )}
 *
 * where culturalDNA comes from ev.cultural_dna (added to Evaluation type below).
 */

import { useState } from 'react'
import {
  RadarChart, PolarGrid, PolarAngleAxis, Radar,
  ResponsiveContainer, Tooltip,
} from 'recharts'
import { cn } from '@/lib/utils'

// ── Types ─────────────────────────────────────────────────────────────────────

export interface CulturalDimension {
  dimension: string          // e.g. "Collaboration style"
  candidate_score: number    // 0-100
  company_score: number      // 0-100
  match_pct: number          // 0-100  (computed or returned by backend)
  risk_note?: string | null  // e.g. "Async discipline gap..."
}

export interface CulturalDNAData {
  overall_match_pct: number          // e.g. 74
  signal_type: string                // e.g. "Behavioral signals only"
  candidate_name: string
  company_name: string
  dimensions: CulturalDimension[]
}

// ── Sub-components ────────────────────────────────────────────────────────────

function MatchBadge({ pct }: { pct: number }) {
  const color =
    pct >= 85 ? 'bg-green-100 text-green-700 border-green-200' :
    pct >= 65 ? 'bg-yellow-50 text-yellow-700 border-yellow-200' :
                'bg-red-50 text-red-600 border-red-200'
  return (
    <span className={cn('text-xs font-semibold px-2 py-0.5 rounded-full border', color)}>
      {pct}%
    </span>
  )
}

function RiskNote({ note }: { note: string }) {
  return (
    <div className="mt-3 bg-amber-50 border border-amber-200 rounded-lg p-3">
      <p className="text-xs font-semibold text-amber-700 mb-0.5">⚠ Risk area to probe in interview</p>
      <p className="text-xs text-amber-800">{note}</p>
    </div>
  )
}

// Custom tooltip for radar chart
function CustomTooltip({ active, payload }: any) {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-white border border-gray-200 rounded-lg shadow-md p-2 text-xs">
      <p className="font-semibold text-gray-700 mb-1">{payload[0]?.payload?.dimension}</p>
      {payload.map((p: any) => (
        <p key={p.name} style={{ color: p.color }}>
          {p.name}: {p.value}
        </p>
      ))}
    </div>
  )
}

// ── Main component ────────────────────────────────────────────────────────────

export default function CulturalDNACard({
  data,
  candidateName,
}: {
  data: CulturalDNAData
  candidateName: string
}) {
  const [tab, setTab] = useState<'radar' | 'signal'>('radar')

  // Build recharts-compatible radar data
  const radarData = data.dimensions.map(d => ({
    dimension: d.dimension.split(' ').slice(0, 1).join(' '), // short label for axis
    fullLabel: d.dimension,
    Candidate: d.candidate_score,
    Company: d.company_score,
  }))

  // Risks to surface
  const risks = data.dimensions.filter(d => d.risk_note)

  return (
    <div className="border border-gray-200 rounded-xl overflow-hidden">
      {/* Header */}
      <div className="bg-gray-900 px-4 py-3 flex items-center justify-between">
        <div>
          <p className="text-xs text-gray-400 font-medium uppercase tracking-wide">Cultural DNA match</p>
          <p className="text-xs text-gray-300 mt-0.5">
            {candidateName} — {data.company_name}
          </p>
        </div>
        {/* Tab toggle */}
        <div className="flex gap-1 bg-gray-800 rounded-lg p-0.5">
          {(['radar', 'signal'] as const).map(t => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={cn(
                'text-xs px-3 py-1.5 rounded-md font-medium transition-all',
                tab === t
                  ? 'bg-white text-gray-900 shadow-sm'
                  : 'text-gray-400 hover:text-gray-200',
              )}
            >
              {t === 'radar' ? 'Radar' : 'Signal breakdown'}
            </button>
          ))}
        </div>
      </div>

      {/* Match badge row */}
      <div className="bg-gray-800 px-4 py-2 flex items-center gap-3">
        <span className="bg-green-500 text-white text-xs font-bold px-2.5 py-1 rounded-full">
          {data.overall_match_pct}% overall match
        </span>
        <span className="text-xs text-gray-400">{data.signal_type} — no self-reported data</span>
      </div>

      {/* Body */}
      <div className="bg-gray-900 p-4">
        {tab === 'radar' ? (
          <div className="flex flex-col md:flex-row gap-4">
            {/* Radar chart */}
            <div className="flex-1 min-h-[240px]">
              <ResponsiveContainer width="100%" height={240}>
                <RadarChart data={radarData} margin={{ top: 10, right: 20, bottom: 10, left: 20 }}>
                  <PolarGrid stroke="#374151" />
                  <PolarAngleAxis
                    dataKey="dimension"
                    tick={{ fill: '#9ca3af', fontSize: 11 }}
                  />
                  <Radar
                    name={candidateName.split(' ')[0]}
                    dataKey="Candidate"
                    stroke="#a78bfa"
                    fill="#a78bfa"
                    fillOpacity={0.25}
                    strokeWidth={2}
                  />
                  <Radar
                    name={data.company_name}
                    dataKey="Company"
                    stroke="#60a5fa"
                    fill="#60a5fa"
                    fillOpacity={0.15}
                    strokeWidth={2}
                    strokeDasharray="5 3"
                  />
                  <Tooltip content={<CustomTooltip />} />
                </RadarChart>
              </ResponsiveContainer>

              {/* Legend */}
              <div className="flex gap-4 justify-center mt-1">
                <div className="flex items-center gap-1.5">
                  <span className="w-3 h-0.5 bg-purple-400 inline-block rounded" />
                  <span className="text-xs text-gray-400">{candidateName.split(' ')[0]} (candidate)</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="w-3 h-0.5 bg-blue-400 inline-block rounded border-dashed" />
                  <span className="text-xs text-gray-400">{data.company_name} (company)</span>
                </div>
              </div>
            </div>

            {/* Quick scores */}
            <div className="md:w-52 space-y-2">
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-3">
                Dimension Scores
              </p>
              {data.dimensions.map(d => (
                <div key={d.dimension} className="flex items-center justify-between">
                  <div className="flex-1 mr-2">
                    <p className="text-xs text-gray-300 font-medium truncate">{d.dimension}</p>
                    <p className="text-[10px] text-gray-500">
                      Candidate {d.candidate_score} · Company {d.company_score}
                    </p>
                  </div>
                  <MatchBadge pct={d.match_pct} />
                </div>
              ))}
            </div>
          </div>
        ) : (
          /* Signal breakdown tab */
          <div className="space-y-3">
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide">Dimension Scores</p>
            {data.dimensions.map(d => (
              <div key={d.dimension} className="bg-gray-800 rounded-lg p-3">
                <div className="flex items-center justify-between mb-2">
                  <p className="text-sm font-semibold text-gray-100">{d.dimension}</p>
                  <MatchBadge pct={d.match_pct} />
                </div>
                <p className="text-xs text-gray-400 mb-2">
                  Candidate {d.candidate_score} · Company {d.company_score}
                </p>
                {/* Bar comparison */}
                <div className="space-y-1.5">
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] text-purple-400 w-16 shrink-0">Candidate</span>
                    <div className="flex-1 bg-gray-700 rounded-full h-1.5">
                      <div
                        className="bg-purple-400 h-1.5 rounded-full transition-all"
                        style={{ width: `${d.candidate_score}%` }}
                      />
                    </div>
                    <span className="text-[10px] text-gray-400 w-6 text-right">{d.candidate_score}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] text-blue-400 w-16 shrink-0">Company</span>
                    <div className="flex-1 bg-gray-700 rounded-full h-1.5">
                      <div
                        className="bg-blue-400 h-1.5 rounded-full transition-all"
                        style={{ width: `${d.company_score}%` }}
                      />
                    </div>
                    <span className="text-[10px] text-gray-400 w-6 text-right">{d.company_score}</span>
                  </div>
                </div>
                {d.risk_note && (
                  <p className="mt-2 text-[10px] text-amber-400 bg-amber-900/30 border border-amber-800/40 rounded px-2 py-1">
                    ⚠ {d.risk_note}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Risk notes (always visible on radar tab) */}
        {tab === 'radar' && risks.length > 0 && (
          <div className="mt-4 space-y-2">
            {risks.map(r => (
              <RiskNote key={r.dimension} note={`${r.risk_note}`} />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}