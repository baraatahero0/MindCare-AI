export default function StatCard({ title, value, subtitle, icon: Icon, iconBgColor, iconColor }) {
  return (
    <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100 flex flex-col justify-between hover:shadow-md transition-shadow">
      <div
        className={`w-12 h-12 rounded-xl flex items-center justify-center mb-4 ${iconBgColor} ${iconColor}`}
      >
        {Icon && <Icon size={24} />}
      </div>
      <div>
        <div className="text-2xl font-bold text-navy mb-1">{value}</div>
        <div className="text-sm font-medium text-slate-700">{title}</div>
        <div className="text-xs text-slate-500 mt-1">{subtitle}</div>
      </div>
    </div>
  );
}
