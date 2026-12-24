import { ShieldAlert, Phone, MapPin, Wind, Users, ArrowLeft } from 'lucide-react';
import Header from '../components/Header';
import { useNavigate } from 'react-router-dom';

export default function EmergencyPage() {
  const navigate = useNavigate();

  return (
    <div className="pb-12 max-w-5xl">
      <Header title="Emergency Help" subtitle="" />

      {/* Red Alert Banner */}
      <div className="bg-red-50 border border-red-200 rounded-2xl p-6 flex items-start gap-4 mb-8 shadow-sm">
        <div className="bg-danger text-white w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0 shadow-sm">
          <ShieldAlert size={28} />
        </div>
        <div>
          <h2 className="text-xl font-bold text-danger mb-1">You are not alone</h2>
          <p className="text-red-900 text-sm">
            It sounds like you may need immediate support. Please contact someone you trust or reach out to emergency support now.
          </p>
        </div>
      </div>

      <div className="mb-8">
        <h3 className="font-bold text-navy text-sm mb-4">Emergency Contacts</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          
          {/* Card 1 */}
          <div className="bg-white p-5 rounded-2xl border border-slate-100 shadow-sm flex flex-col h-full">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-10 h-10 rounded-xl bg-teal-50 text-teal-600 flex items-center justify-center">
                <Users size={20} />
              </div>
              <div>
                <h4 className="font-bold text-navy text-sm">Campus Counseling Services</h4>
                <p className="text-xs text-slate-500">Professional student mental health support</p>
              </div>
            </div>
            <div className="mt-auto pt-4">
               <button className="w-full py-2 bg-mint text-teal-700 hover:bg-teal-100 rounded-xl text-sm font-medium transition-colors flex justify-center items-center gap-2">
                 <Phone size={16} /> Contact Counseling
               </button>
            </div>
          </div>

          {/* Card 2 */}
          <div className="bg-white p-5 rounded-2xl border border-slate-100 shadow-sm flex flex-col h-full">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-10 h-10 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center">
                <ShieldAlert size={20} />
              </div>
              <div>
                <h4 className="font-bold text-navy text-sm">Campus Security</h4>
                <p className="text-xs text-slate-500">Immediate on-campus safety assistance</p>
              </div>
            </div>
            <div className="mt-auto pt-4">
               <button className="w-full py-2 bg-slate-50 text-blue-600 hover:bg-blue-50 rounded-xl text-sm font-medium transition-colors flex justify-center items-center gap-2">
                 <Phone size={16} /> Call Security
               </button>
            </div>
          </div>

          {/* Card 3 */}
          <div className="bg-white p-5 rounded-2xl border border-slate-100 shadow-sm flex flex-col h-full">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-10 h-10 rounded-xl bg-red-50 text-danger flex items-center justify-center">
                <Phone size={20} />
              </div>
              <div>
                <h4 className="font-bold text-navy text-sm">Local Emergency Number</h4>
                <p className="text-xs text-slate-500">For urgent danger or medical emergencies</p>
              </div>
            </div>
            <div className="mt-auto pt-4">
               <button className="w-full py-2 bg-red-50 text-danger hover:bg-red-100 rounded-xl text-sm font-medium transition-colors flex justify-center items-center gap-2">
                 <Phone size={16} /> Call Emergency Support
               </button>
            </div>
          </div>

          {/* Card 4 */}
          <div className="bg-white p-5 rounded-2xl border border-slate-100 shadow-sm flex flex-col h-full">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-10 h-10 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center">
                <Phone size={20} />
              </div>
              <div>
                <h4 className="font-bold text-navy text-sm">Mental Health Hotline</h4>
                <p className="text-xs text-slate-500">Speak to someone trained to help</p>
              </div>
            </div>
            <div className="mt-auto pt-4">
               <button className="w-full py-2 bg-purple-50 text-purple-700 hover:bg-purple-100 rounded-xl text-sm font-medium transition-colors flex justify-center items-center gap-2">
                 <Phone size={16} /> Call Hotline
               </button>
            </div>
          </div>

        </div>
      </div>

      <div className="flex gap-4 mb-10">
        <button className="flex-1 bg-danger hover:bg-red-600 text-white font-medium py-3 rounded-xl shadow-sm transition-colors flex items-center justify-center gap-2">
          <Phone size={18} />
          Call Emergency Support
        </button>
        <button className="flex-1 bg-white border border-teal-200 text-teal-600 hover:bg-mint font-medium py-3 rounded-xl shadow-sm transition-colors flex items-center justify-center gap-2">
          <Wind size={18} />
          View Coping Steps
        </button>
        <button 
          onClick={() => navigate('/chat')}
          className="flex-1 bg-white border border-slate-200 text-slate-600 hover:bg-slate-50 font-medium py-3 rounded-xl shadow-sm transition-colors flex items-center justify-center gap-2"
        >
          <ArrowLeft size={18} />
          Return to Chat
        </button>
      </div>

      {/* Immediate Coping Steps */}
      <div className="bg-white rounded-2xl p-6 border border-slate-100 shadow-sm">
        <h3 className="font-bold text-navy text-sm mb-4 flex items-center gap-2">
          <ShieldAlert size={18} className="text-teal-500" />
          Immediate Coping Steps
        </h3>
        <div className="space-y-4">
          {[
            { id: 1, text: "Move to a safe place", icon: MapPin },
            { id: 2, text: "Contact someone you trust", icon: Users },
            { id: 3, text: "Take slow breaths", icon: Wind },
            { id: 4, text: "Avoid being alone if you feel unsafe", icon: ShieldAlert }
          ].map((step) => (
            <div key={step.id} className="flex items-center gap-4 bg-slate-50 p-3 rounded-xl">
              <div className="w-8 h-8 rounded-full bg-teal-600 text-white flex items-center justify-center font-bold text-sm">
                {step.id}
              </div>
              <span className="text-slate-700 text-sm font-medium">{step.text}</span>
            </div>
          ))}
        </div>
      </div>

    </div>
  );
}
