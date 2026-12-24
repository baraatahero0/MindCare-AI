import { NavLink, useNavigate } from 'react-router-dom';
import { MessageSquare, LayoutDashboard, History, Phone, User, BrainCircuit, CalendarCheck, Moon, Sun, LogOut } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Sidebar({ theme = 'light', onToggleTheme }) {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const isDark = theme === 'dark';

  const navItems = [
    { name: 'Chat Assistant', path: '/chat', icon: MessageSquare },
    { name: 'Mood Dashboard', path: '/dashboard', icon: LayoutDashboard },
    { name: 'Daily Check-in', path: '/daily-checkin', icon: CalendarCheck },
    { name: 'History', path: '/history', icon: History },
    { name: 'Emergency Help', path: '/emergency', icon: Phone, isEmergency: true },
    { name: 'Profile / Settings', path: '/profile', icon: User },
  ];

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  return (
    <div className="w-[260px] h-screen bg-white border-r border-slate-200 fixed left-0 top-0 flex flex-col pt-6 pb-8 shadow-sm transition-colors">
      <div className="flex items-center gap-3 px-6 mb-10">
        <div className="w-10 h-10 rounded-xl bg-teal-600 text-white flex items-center justify-center shadow-md">
          <BrainCircuit size={24} />
        </div>
        <div>
          <h1 className="font-bold text-navy text-lg leading-tight">MindCare</h1>
          <p className="text-xs text-slate-500">Student Wellness Assistant</p>
        </div>
      </div>

      <nav className="flex-1 px-4 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.name}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 ${
                isActive
                  ? 'bg-mint text-teal-600 border border-teal-200 shadow-sm'
                  : 'text-slate-600 hover:bg-slate-50 hover:text-navy'
              }`
            }
          >
            <item.icon size={20} className={item.isEmergency ? 'text-slate-600' : ''} />
            <span className="font-medium text-sm">{item.name}</span>
            {item.isEmergency && (
              <span className="ml-auto text-[10px] font-bold text-danger bg-red-50 px-2 py-0.5 rounded-full">
                SOS
              </span>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="px-4 mt-auto space-y-3">
        <div className="px-3 py-3 rounded-xl bg-slate-50 border border-slate-100">
          <p className="text-xs text-slate-400">Signed in as</p>
          <p className="text-sm font-semibold text-navy truncate">{user?.full_name || 'MindCare User'}</p>
          <p className="text-xs text-slate-500 truncate">{user?.email}</p>
        </div>

        <button
          type="button"
          onClick={onToggleTheme}
          className="w-full bg-slate-50 hover:bg-mint border border-slate-200 text-slate-700 font-medium py-3 rounded-xl shadow-sm transition-colors flex items-center justify-center gap-2"
          aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
        >
          {isDark ? <Sun size={18} /> : <Moon size={18} />}
          {isDark ? 'Light Mode' : 'Dark Mode'}
        </button>

        <button
          onClick={() => navigate('/emergency')}
          className="w-full bg-danger hover:bg-red-600 text-white font-medium py-3 rounded-xl shadow-sm transition-colors flex items-center justify-center gap-2"
        >
          <Phone size={18} />
          SOS / Need Help Now
        </button>

        <button
          type="button"
          onClick={handleLogout}
          className="w-full bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 font-medium py-3 rounded-xl shadow-sm transition-colors flex items-center justify-center gap-2"
        >
          <LogOut size={18} />
          Logout
        </button>
      </div>
    </div>
  );
}
