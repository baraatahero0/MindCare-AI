import { useState, useRef, useEffect } from 'react';
import Header from '../components/Header';
import ChatBubble from '../components/ChatBubble';
import WellnessSnapshot from '../components/WellnessSnapshot';
import { Send, Shield, AlertTriangle, Plus } from 'lucide-react';
import { sendChatMessage, startChatSession } from '../services/api';

const initialAssistantMessage = {
  id: 1,
  isUser: false,
  text: "Hello! I'm MindCare. What's on your mind today?",
  isCrisis: false
};

export default function ChatPage() {
  const [messages, setMessages] = useState([initialAssistantMessage]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [activeSessionId, setActiveSessionId] = useState(null);
  const [analysis, setAnalysis] = useState({
    emotion: 'Neutral',
    confidence: 0,
    distressScore: 0.1,
    safetyStatus: 'Stable',
    riskLevel: 'Low',
    recommendedAction: 'Daily Check-in'
  });
  
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const handleNewChat = async () => {
    try {
      const session = await startChatSession();
      setActiveSessionId(session.session_id);
    } catch (error) {
      console.warn('Could not pre-create chat session. The backend will create one on first message:', error.message);
      setActiveSessionId(null);
    }

    setInput('');
    setMessages([{ ...initialAssistantMessage, id: Date.now() }]);
  };

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = input;
    setInput('');
    setMessages(prev => [...prev, { id: Date.now(), isUser: true, text: userMessage, isCrisis: false }]);
    setIsTyping(true);

    try {
      const result = await sendChatMessage(userMessage, null, activeSessionId);

      if (result.session_id) {
        setActiveSessionId(result.session_id);
      }

      setAnalysis({
        emotion: result.emotion,
        confidence: result.confidence ? Math.round(result.confidence * 100) : 0,
        distressScore: result.distress_score,
        safetyStatus: result.safety_status,
        riskLevel: result.risk_level === 'high' ? 'High' : result.risk_level === 'medium' ? 'Moderate' : 'Low',
        recommendedAction: result.recommended_action || 'Daily Check-in'
      });

      setMessages(prev => [...prev, {
        id: Date.now(),
        isUser: false,
        text: result.reply,
        isCrisis: result.crisis_detected
      }]);

    } catch (error) {
      console.error('Chat API unavailable:', error.message);
      setMessages(prev => [...prev, {
        id: Date.now(),
        isUser: false,
        text: "I'm having trouble connecting to MindCare right now. Please check that the backend is running and try again.",
        isCrisis: false
      }]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="h-[calc(100vh-4rem)] flex flex-col">
      <Header 
        title="MindCare" 
        subtitle="Talk freely. Detection runs quietly in the background for your dashboard." 
        rightContent={
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={handleNewChat}
              className="flex items-center gap-2 bg-teal-600 hover:bg-teal-700 text-white px-3 py-1.5 rounded-full text-sm font-medium shadow-sm transition-colors"
            >
              <Plus size={16} />
              New Chat
            </button>
            <div className="flex items-center gap-2 bg-white px-3 py-1.5 rounded-full border border-slate-200 text-sm font-medium text-slate-600 shadow-sm">
              <Shield size={16} className="text-teal-500" />
              Private Session
            </div>
          </div>
        }
      />

      <div className="flex-1 flex gap-6 min-h-0">
        <div className="flex-1 flex flex-col bg-slate-50/50 rounded-3xl border border-slate-200 overflow-hidden relative shadow-inner">
          <div className="flex-1 overflow-y-auto p-6 scroll-smooth">
            {messages.map(msg => (
              <div key={msg.id}>
                {msg.isCrisis && !msg.isUser && (
                  <div className="flex items-start gap-3 bg-red-50 border border-red-200 rounded-2xl p-4 mb-4 mx-2">
                    <AlertTriangle size={20} className="text-danger flex-shrink-0 mt-0.5" />
                    <div>
                      <p className="text-sm font-bold text-danger">Crisis Support Activated</p>
                      <p className="text-xs text-red-700 mt-0.5">Safety Gate showed the fixed emergency support response.</p>
                    </div>
                  </div>
                )}
                <ChatBubble message={msg.text} isUser={msg.isUser} isCrisis={msg.isCrisis} />
              </div>
            ))}
            {isTyping && (
              <div className="flex items-start gap-4 mb-6">
                 <div className="flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center shadow-sm bg-teal-600 text-white">
                  <span className="animate-pulse">...</span>
                 </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="p-4 bg-white border-t border-slate-200 shadow-sm z-10">
            <form onSubmit={handleSend} className="relative flex items-center">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Message MindCare..."
                className="w-full bg-slate-50 border border-slate-200 rounded-2xl py-4 pl-6 pr-16 focus:outline-none focus:border-teal-500 focus:ring-1 focus:ring-teal-500 transition-all text-sm"
              />
              <button
                type="submit"
                disabled={!input.trim() || isTyping}
                className="absolute right-2 w-10 h-10 bg-teal-600 hover:bg-teal-700 disabled:bg-slate-300 text-white rounded-xl flex items-center justify-center transition-colors"
              >
                <Send size={18} />
              </button>
            </form>
            <div className="text-center mt-3">
              <p className="text-[10px] text-slate-400">
                This assistant is not a replacement for professional medical care.
              </p>
            </div>
          </div>
        </div>

        <div className="w-80 flex-shrink-0 flex flex-col overflow-y-auto pr-2 custom-scrollbar">
          <WellnessSnapshot analysis={analysis} />
        </div>
      </div>
    </div>
  );
}
