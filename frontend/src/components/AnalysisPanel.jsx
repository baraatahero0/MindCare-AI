import { ShieldAlert, ShieldCheck, Activity } from 'lucide-react';

export default function AnalysisPanel({ analysis }) {
  if (!analysis) return null;

  const getEmotionColor = (emotion) => {
    switch (emotion) {
      case 'Anxiety': return 'bg-purpleBadge';
      case 'Stress': return 'bg-orangeBadge';
      case 'Sadness': return 'bg-blueBadge';
      case 'Calm':
      case 'Neutral': return 'bg-greenBadge';
      case 'High Risk': return 'bg-danger';
      default: return 'bg-slate-500';
    }
  };

  return (
    <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100 mb-6">
      <h3 className="font-bold text-navy mb-4 flex items-center gap-2 text-sm">
        <Activity size={18} className="text-teal-500" />
        AI Analysis
      </h3>
      
      <div className="space-y-4">
        {/* Detected Emotion */}
        <div>
          <div className="flex justify-between text-xs mb-1">
            <span className="text-slate-500">Detected Emotion</span>
            <span className="font-medium text-navy">{analysis.emotion}</span>
          </div>
          <div className="w-full bg-slate-100 rounded-full h-2">
            <div
              className={`${getEmotionColor(analysis.emotion)} h-2 rounded-full transition-all duration-500`}
              style={{ width: `${analysis.confidence}%` }}
            ></div>
          </div>
          <div className="text-right text-[10px] text-slate-400 mt-1">{analysis.confidence}% confidence</div>
        </div>

        {/* Distress Score */}
        <div>
          <div className="flex justify-between text-xs mb-1">
            <span className="text-slate-500">Distress Score</span>
            <span className="font-medium text-navy">{(analysis.distressScore * 10).toFixed(1)}/10</span>
          </div>
          <div className="w-full bg-slate-100 rounded-full h-2">
            <div
              className="bg-orangeBadge h-2 rounded-full transition-all duration-500"
              style={{ width: `${analysis.distressScore * 100}%` }}
            ></div>
          </div>
        </div>

        {/* Safety Status */}
        <div className={`mt-4 p-3 rounded-xl flex items-start gap-3 border ${
          analysis.riskLevel === 'High' 
            ? 'bg-red-50 border-red-100 text-danger' 
            : analysis.riskLevel === 'Moderate'
              ? 'bg-amber-50 border-amber-200 text-amber-700'
              : 'bg-mint border-teal-100 text-teal-700'
        }`}>
          {analysis.riskLevel === 'High' ? (
            <ShieldAlert size={20} className="flex-shrink-0 mt-0.5" />
          ) : (
            <ShieldCheck size={20} className="flex-shrink-0 mt-0.5" />
          )}
          <div>
            <div className="font-bold text-sm">Safety Status: {analysis.safetyStatus}</div>
            <div className="text-xs opacity-80 mt-0.5">Risk Level: {analysis.riskLevel}</div>
          </div>
        </div>
      </div>
    </div>
  );
}
