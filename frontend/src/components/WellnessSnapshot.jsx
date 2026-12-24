import { Calendar, MessageSquare, ArrowRight, Activity } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export default function WellnessSnapshot({ analysis }) {
  const navigate = useNavigate();

  if (!analysis) return null;

  const moodText = analysis.distressScore > 0.7 ? 'Needs support' : analysis.distressScore > 0.4 ? 'Managing' : 'Steady';

  return (
    <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100">
      <h3 className="font-bold text-navy mb-4 flex items-center gap-2 text-sm">
        <Calendar size={18} className="text-teal-500" />
        Today's Wellness Snapshot
      </h3>
      
      <div className="space-y-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-slate-50 flex items-center justify-center text-teal-500">
             <Activity size={18} />
          </div>
          <div>
            <div className="text-xs text-slate-500">Current State</div>
            <div className="font-medium text-navy text-sm">{moodText}</div>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-slate-50 flex items-center justify-center text-teal-500">
             <MessageSquare size={18} />
          </div>
          <div>
            <div className="text-xs text-slate-500">Conversation</div>
            <div className="font-medium text-navy text-sm">Active chat session</div>
          </div>
        </div>

        <div className="mt-4 pt-4 border-t border-slate-100">
          <div className="text-xs text-slate-500 mb-2">Suggested Next Step</div>
          <button
            type="button"
            onClick={() => navigate('/daily-checkin')}
            className="w-full py-2 px-3 bg-slate-50 hover:bg-mint text-teal-700 text-sm font-medium rounded-xl transition-colors flex items-center justify-between border border-slate-100"
          >
            Daily Check-in
            <ArrowRight size={16} />
          </button>
        </div>
      </div>
    </div>
  );
}
