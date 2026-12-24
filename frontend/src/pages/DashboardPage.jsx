import { useState, useEffect } from 'react';
import Header from '../components/Header';
import StatCard from '../components/StatCard';
import { getDashboardSummary } from '../services/api';
import { Activity, BrainCircuit, LineChart, CalendarCheck } from 'lucide-react';
import { 
  LineChart as RechartsLineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, BarChart, Bar, Legend
} from 'recharts';

export default function DashboardPage() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    getDashboardSummary()
      .then((summary) => {
        setData(summary);
        setError('');
      })
      .catch((err) => {
        console.error('Dashboard API unavailable:', err.message);
        setError('Could not load stored dashboard data. Make sure the backend is running.');
      });
  }, []);

  if (error) {
    return <div className="p-8 text-sm text-danger">{error}</div>;
  }

  if (!data) return <div className="p-8">Loading dashboard...</div>;

  const recentEntries = data.recentEntries || [];

  const getEmotionClass = (emotion) => {
    switch (emotion) {
      case 'Anxiety': return 'bg-purple-50 text-purpleBadge';
      case 'Sadness': return 'bg-blue-50 text-blueBadge';
      case 'Stress': return 'bg-orange-50 text-orangeBadge';
      case 'High Risk': return 'bg-red-50 text-danger';
      default: return 'bg-slate-100 text-slate-600';
    }
  };

  return (
    <div className="pb-12">
      <Header 
        title="Mood Dashboard" 
        subtitle="Stored chat detections and daily check-ins power these wellness insights." 
      />

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <StatCard 
          title="Today's Wellness" 
          value={`${data.stats.todayMood} / 10`} 
          subtitle={data.stats.todayMoodText}
          icon={Activity}
          iconBgColor="bg-teal-100"
          iconColor="text-teal-600"
        />
        <StatCard 
          title="Latest Detected State" 
          value={data.stats.latestEmotion} 
          subtitle={`${data.stats.latestEmotionConfidence}% confidence`}
          icon={BrainCircuit}
          iconBgColor="bg-purple-100"
          iconColor="text-purple-600"
        />
        <StatCard 
          title="Avg Distress Score" 
          value={data.stats.avgDistress} 
          subtitle="Last 7 days"
          icon={LineChart}
          iconBgColor="bg-orange-100"
          iconColor="text-orange-600"
        />
        <StatCard 
          title="Daily Check-ins" 
          value={data.stats.totalCheckins ?? 0} 
          subtitle={`${data.stats.totalConversations ?? 0} chat sessions stored`}
          icon={CalendarCheck}
          iconBgColor="bg-blue-100"
          iconColor="text-blue-600"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2 bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
          <h3 className="font-bold text-navy mb-6 text-sm">Daily Distress Trend</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <RechartsLineChart data={data.distressTrend}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{fill: '#94a3b8', fontSize: 12}} dy={10} />
                <YAxis axisLine={false} tickLine={false} tick={{fill: '#94a3b8', fontSize: 12}} dx={-10} domain={[0, 1]} />
                <Tooltip 
                  contentStyle={{borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)'}}
                />
                <Line type="monotone" dataKey="score" stroke="#14b8a6" strokeWidth={3} dot={{r: 4, fill: '#14b8a6', strokeWidth: 0}} activeDot={{r: 6}} />
              </RechartsLineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
          <h3 className="font-bold text-navy mb-6 text-sm">Weekly Label Distribution</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.emotionDistribution}
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {data.emotionDistribution.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)'}}
                />
                <Legend iconType="circle" wrapperStyle={{fontSize: '12px', color: '#64748b'}} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 mb-8">
        <h3 className="font-bold text-navy mb-6 text-sm">Mood Rating History</h3>
        <div className="h-48">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.moodHistory} barSize={60}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{fill: '#94a3b8', fontSize: 12}} dy={10} />
              <YAxis axisLine={false} tickLine={false} tick={{fill: '#94a3b8', fontSize: 12}} dx={-10} domain={[0, 10]} />
              <Tooltip 
                cursor={{fill: '#f8fafc'}}
                contentStyle={{borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)'}}
              />
              <Bar dataKey="rating" fill="#14b8a6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
        <div className="p-6 border-b border-slate-100">
          <h3 className="font-bold text-navy text-sm">Recent Stored Detections</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-600">
            <thead className="text-xs text-slate-400 bg-slate-50 uppercase">
              <tr>
                <th className="px-6 py-4 font-medium">Date</th>
                <th className="px-6 py-4 font-medium">Source</th>
                <th className="px-6 py-4 font-medium">Mood Rating</th>
                <th className="px-6 py-4 font-medium">Detected State</th>
                <th className="px-6 py-4 font-medium">Text Preview</th>
              </tr>
            </thead>
            <tbody>
              {recentEntries.length === 0 ? (
                <tr>
                  <td colSpan="5" className="px-6 py-8 text-slate-500">No stored detections yet.</td>
                </tr>
              ) : recentEntries.map((entry) => (
                <tr key={entry.id} className="border-b border-slate-50 hover:bg-slate-50 transition-colors">
                  <td className="px-6 py-4 whitespace-nowrap">{entry.date}</td>
                  <td className="px-6 py-4 whitespace-nowrap">{entry.source || 'Chat'}</td>
                  <td className="px-6 py-4 font-bold text-navy">{entry.mood}</td>
                  <td className="px-6 py-4">
                    <span className={`px-3 py-1 rounded-full text-xs font-medium ${getEmotionClass(entry.emotion)}`}>
                      {entry.emotion}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-slate-500 italic">{entry.preview}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
}
