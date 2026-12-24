import { useEffect, useState } from 'react';
import Header from '../components/Header';
import { submitDailyCheckin, getDailyCheckinHistory, deleteDailyCheckin } from '../services/api';
import { CalendarCheck, Send, ShieldAlert, Trash2 } from 'lucide-react';

const emptyResult = null;

export default function DailyCheckinPage() {
  const [note, setNote] = useState('');
  const [history, setHistory] = useState([]);
  const [latestResult, setLatestResult] = useState(emptyResult);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  const loadHistory = () => {
    getDailyCheckinHistory()
      .then(setHistory)
      .catch((err) => {
        console.error('Daily check-in history unavailable:', err.message);
        setHistory([]);
      });
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!note.trim() || isSubmitting) return;

    setIsSubmitting(true);
    setError('');

    try {
      const result = await submitDailyCheckin(note.trim());
      setLatestResult(result);
      setNote('');
      loadHistory();
    } catch (err) {
      console.error('Failed to submit daily check-in:', err);
      setError('Could not save your check-in. Please make sure the backend is running.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDelete = async (checkinId) => {
    try {
      await deleteDailyCheckin(checkinId);
      setHistory(prev => prev.filter(item => item.id !== checkinId));
      if (latestResult?.id === checkinId) {
        setLatestResult(emptyResult);
      }
    } catch (err) {
      console.error('Failed to delete daily check-in:', err);
    }
  };

  const getLabelText = (label) => {
    switch (label) {
      case 'academic_stress': return 'Academic Stress';
      case 'anxiety': return 'Anxiety';
      case 'depression': return 'Depression / Low Mood';
      case 'crisis': return 'Crisis';
      default: return 'Normal';
    }
  };

  const formatDistressScore = (score) => {
    const numericScore = Number(score || 0);
    return `${(numericScore * 10).toFixed(1)}/10`;
  };

  const getBadgeStyles = (label) => {
    switch (label) {
      case 'normal': return 'bg-green-50 text-green-700 border-green-100';
      case 'academic_stress': return 'bg-orange-50 text-orangeBadge border-orange-100';
      case 'anxiety': return 'bg-purple-50 text-purpleBadge border-purple-100';
      case 'depression': return 'bg-blue-50 text-blueBadge border-blue-100';
      case 'crisis': return 'bg-red-50 text-danger border-red-100';
      default: return 'bg-green-50 text-green-700 border-green-100';
    }
  };

  return (
    <div className="pb-12 max-w-5xl">
      <Header
        title="Daily Check-in"
        subtitle="Write a short note about your day. MindCare stores the wellness detection for your dashboard."
      />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <form onSubmit={handleSubmit} className="lg:col-span-2 bg-white rounded-2xl p-6 border border-slate-100 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <CalendarCheck size={20} className="text-teal-500" />
            <h2 className="font-bold text-navy text-sm">Today's Note</h2>
          </div>

          <textarea
            value={note}
            onChange={(event) => setNote(event.target.value)}
            rows={9}
            placeholder="Write how your day is going, what felt heavy, or what went well..."
            className="w-full resize-none rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-700 focus:outline-none focus:border-teal-500 focus:ring-1 focus:ring-teal-500"
          />

          {error && <p className="mt-3 text-sm text-danger">{error}</p>}

          <div className="mt-4 flex justify-end">
            <button
              type="submit"
              disabled={!note.trim() || isSubmitting}
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-teal-600 text-white text-sm font-medium hover:bg-teal-700 disabled:bg-slate-300 disabled:cursor-not-allowed transition-colors"
            >
              <Send size={16} />
              {isSubmitting ? 'Saving...' : 'Submit Check-in'}
            </button>
          </div>
        </form>

        <div className="bg-white rounded-2xl p-6 border border-slate-100 shadow-sm h-fit">
          <h2 className="font-bold text-navy text-sm mb-4">Latest Result</h2>
          {latestResult ? (
            <div className="space-y-4">
              {latestResult.crisis_detected && (
                <div className="rounded-xl border border-red-100 bg-red-50 p-3 text-sm text-danger flex gap-2">
                  <ShieldAlert size={18} className="flex-shrink-0 mt-0.5" />
                  <span>{latestResult.safety_response}</span>
                </div>
              )}

              <div>
                <div className="text-xs text-slate-500 mb-1">Detected Wellness State</div>
                <span className={`inline-flex px-3 py-1 rounded-full border text-xs font-bold capitalize ${getBadgeStyles(latestResult.final_label)}`}>
                  {getLabelText(latestResult.final_label)}
                </span>
              </div>

              <div>
                <div className="text-xs text-slate-500 mb-1">Distress Score</div>
                <div className="font-bold text-navy">{formatDistressScore(latestResult.distress_score)}</div>
              </div>

              <div>
                <div className="text-xs text-slate-500 mb-1">Suggested Action</div>
                <p className="text-sm text-slate-600 leading-relaxed">{latestResult.suggested_action}</p>
              </div>
            </div>
          ) : (
            <p className="text-sm text-slate-500 leading-relaxed">Your submitted check-in result will appear here.</p>
          )}
        </div>
      </div>

      <div className="mt-8 bg-white rounded-2xl border border-slate-100 shadow-sm overflow-hidden">
        <div className="p-6 border-b border-slate-100">
          <h2 className="font-bold text-navy text-sm">Recent Check-ins</h2>
        </div>

        {history.length === 0 ? (
          <div className="p-6 text-sm text-slate-500">No daily check-ins yet.</div>
        ) : (
          <div className="divide-y divide-slate-100">
            {history.map((item) => (
              <div key={item.id} className="p-5 flex items-start justify-between gap-4">
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-3 mb-2">
                    <span className="text-xs font-medium text-slate-400">{item.timestamp_label}</span>
                    <span className={`px-2 py-0.5 rounded-full border text-[10px] font-bold capitalize ${getBadgeStyles(item.final_label)}`}>
                      {getLabelText(item.final_label)}
                    </span>
                    <span className="text-xs text-slate-400">Distress {formatDistressScore(item.distress_score)}</span>
                  </div>
                  <p className="text-sm text-slate-700 mb-2">{item.note_text}</p>
                  <p className="text-xs text-slate-500">{item.suggested_action}</p>
                </div>
                <button
                  type="button"
                  onClick={() => handleDelete(item.id)}
                  className="w-9 h-9 rounded-xl border border-red-100 text-danger bg-red-50 hover:bg-red-100 flex items-center justify-center flex-shrink-0"
                  title="Delete check-in"
                >
                  <Trash2 size={16} />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
