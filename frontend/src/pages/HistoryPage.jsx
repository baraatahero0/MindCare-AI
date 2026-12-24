import { useState, useEffect } from 'react';
import Header from '../components/Header';
import { clearChatHistory, deleteChatSession, getChatHistory } from '../services/api';
import { BrainCircuit, ChevronRight, Trash2 } from 'lucide-react';

export default function HistoryPage() {
  const [history, setHistory] = useState(null);
  const [error, setError] = useState('');
  const [isClearing, setIsClearing] = useState(false);

  const loadHistory = () => {
    return getChatHistory()
      .then((data) => {
        setHistory(data);
        setError('');
      })
      .catch((err) => {
        console.error('History API unavailable:', err.message);
        setHistory([]);
        setError('Could not load stored chat history. Make sure the backend is running.');
      });
  };

  useEffect(() => {
    loadHistory();
  }, []);

  if (!history) return <div className="p-8">Loading history...</div>;

  const getEmotionStyles = (emotion) => {
    switch (emotion) {
      case 'Anxiety': return 'bg-purple-50 text-purpleBadge border-purple-100';
      case 'Stress': return 'bg-orange-50 text-orangeBadge border-orange-100';
      case 'Sadness': return 'bg-blue-50 text-blueBadge border-blue-100';
      case 'High Risk': return 'bg-red-50 text-danger border-red-100';
      case 'Positive': return 'bg-green-50 text-greenBadge border-green-100';
      case 'Calm':
      case 'Neutral': return 'bg-teal-50 text-teal-600 border-teal-100';
      default: return 'bg-slate-50 text-slate-600 border-slate-100';
    }
  };

  const handleDelete = async (session) => {
    if (!session.session_id) return;

    try {
      await deleteChatSession(session.session_id);
      setHistory(prev => prev.filter(item => item.session_id !== session.session_id));
    } catch (err) {
      console.error('Failed to delete chat session:', err);
    }
  };

  const handleClear = async () => {
    if (isClearing) return;

    setIsClearing(true);
    try {
      await clearChatHistory();
      setHistory([]);
    } catch (err) {
      console.error('Failed to clear chat history:', err);
    } finally {
      setIsClearing(false);
    }
  };

  return (
    <div className="pb-12 max-w-4xl">
      <Header 
        title="Conversation History" 
        subtitle="Review stored chat sessions and delete conversations you no longer need." 
      />

      {error && <div className="mb-4 text-sm text-danger">{error}</div>}

      <div className="flex justify-between items-center mb-4">
        <p className="text-xs text-slate-400">
          {history.length} saved {history.length === 1 ? 'session' : 'sessions'}
        </p>
        <button
          type="button"
          onClick={handleClear}
          disabled={isClearing || history.length === 0}
          className="flex items-center gap-2 px-3 py-2 rounded-xl border border-red-200 bg-red-50 text-danger text-xs font-medium hover:bg-red-100 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Trash2 size={14} />
          {isClearing ? 'Clearing...' : 'Clear History'}
        </button>
      </div>

      {history.length === 0 ? (
        <div className="bg-white rounded-2xl p-8 shadow-sm border border-slate-100 text-sm text-slate-500">
          No saved conversations yet. Start a chat to build your wellness history.
        </div>
      ) : (
        <div className="space-y-4">
          {history.map((session) => (
            <div 
              key={`${session.session_id}-${session.id}`} 
              className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100 flex items-center justify-between hover:shadow-md transition-all group"
            >
              <div className="flex items-start gap-4 min-w-0">
                <div className={`w-12 h-12 rounded-xl flex items-center justify-center border flex-shrink-0 ${getEmotionStyles(session.emotion)}`}>
                  <BrainCircuit size={24} />
                </div>
                
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-3 mb-1">
                    <span className="font-bold text-navy text-sm">{session.date}</span>
                    <span className="text-xs text-slate-400">{session.duration}</span>
                    <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${getEmotionStyles(session.emotion)} border-none bg-opacity-20`}>
                      {session.emotion}
                    </span>
                  </div>
                  <p className="text-sm text-slate-500 line-clamp-2">{session.summary}</p>
                </div>
              </div>

              <div className="flex items-center gap-4 flex-shrink-0 ml-4">
                <div className="text-right">
                  <div className="text-[10px] text-slate-400 uppercase font-medium tracking-wider mb-0.5">Distress</div>
                  <div className={`text-sm font-bold ${session.distress > 0.6 ? 'text-danger' : session.distress > 0.4 ? 'text-orangeBadge' : 'text-teal-600'}`}>
                    {session.distress}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => handleDelete(session)}
                  disabled={!session.session_id}
                  className="w-9 h-9 rounded-xl border border-red-100 text-danger bg-red-50 hover:bg-red-100 flex items-center justify-center disabled:opacity-40 disabled:cursor-not-allowed"
                  title="Delete chat session"
                >
                  <Trash2 size={16} />
                </button>
                <ChevronRight size={20} className="text-slate-300 group-hover:text-teal-500 transition-colors" />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
