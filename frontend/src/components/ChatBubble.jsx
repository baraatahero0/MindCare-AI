import { BrainCircuit, User, ShieldAlert } from 'lucide-react';

export default function ChatBubble({ message, isUser, isCrisis = false }) {
  return (
    <div className={`flex items-start gap-4 mb-6 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div
        className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center shadow-sm ${
          isUser
            ? 'bg-mint text-teal-600'
            : isCrisis
              ? 'bg-danger text-white'
              : 'bg-teal-600 text-white'
        }`}
      >
        {isUser ? <User size={20} /> : isCrisis ? <ShieldAlert size={20} /> : <BrainCircuit size={20} />}
      </div>
      <div
        className={`max-w-[70%] p-4 rounded-2xl text-sm leading-relaxed shadow-sm ${
          isUser
            ? 'bg-teal-500 text-white rounded-tr-sm'
            : isCrisis
              ? 'bg-red-50 text-red-900 border border-red-200 rounded-tl-sm'
              : 'bg-white text-navy border border-slate-100 rounded-tl-sm'
        }`}
      >
        {message}
      </div>
    </div>
  );
}
