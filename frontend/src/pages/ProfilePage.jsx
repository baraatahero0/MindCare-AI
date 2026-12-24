import { useEffect, useState } from 'react';
import Header from '../components/Header';
import { User, Save, LockKeyhole } from 'lucide-react';
import { getProfile, updateProfile } from '../services/api';
import { useAuth } from '../context/AuthContext';

const emptyProfile = {
  display_name: 'Demo Student',
  email: 'student@university.edu',
  age: '',
  gender: '',
  university: '',
  course: '',
  year_level: '',
  emergency_contact: '',
  preferred_language: 'English'
};

export default function ProfilePage() {
  const { user, refreshUser, changePassword } = useAuth();
  const [profile, setProfile] = useState(emptyProfile);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [saveStatus, setSaveStatus] = useState('');
  const [passwordForm, setPasswordForm] = useState({
    currentPassword: '',
    newPassword: '',
    confirmNewPassword: '',
  });
  const [passwordStatus, setPasswordStatus] = useState('');
  const [isChangingPassword, setIsChangingPassword] = useState(false);

  useEffect(() => {
    getProfile()
      .then((data) => {
        setProfile({ ...emptyProfile, ...data, age: data.age ?? '' });
      })
      .catch((error) => {
        console.warn('Profile API unavailable, using local defaults:', error.message);
        setProfile(emptyProfile);
      })
      .finally(() => setIsLoading(false));
  }, []);

  const handleProfileChange = (field, value) => {
    setProfile(prev => ({ ...prev, [field]: value }));
  };

  const handleSaveProfile = async (event) => {
    event.preventDefault();
    setIsSaving(true);
    setSaveStatus('');

    try {
      const payload = {
        ...profile,
        age: profile.age === '' ? null : Number(profile.age)
      };
      const saved = await updateProfile(payload);
      setProfile({ ...emptyProfile, ...saved, age: saved.age ?? '' });
      await refreshUser();
      setSaveStatus('Profile saved');
    } catch (error) {
      console.error('Failed to save profile:', error);
      setSaveStatus('Could not save profile');
    } finally {
      setIsSaving(false);
    }
  };

  const handlePasswordChange = (field, value) => {
    setPasswordForm(prev => ({ ...prev, [field]: value }));
  };

  const handleChangePassword = async (event) => {
    event.preventDefault();
    setPasswordStatus('');

    if (passwordForm.newPassword.length < 8) {
      setPasswordStatus('New password must be at least 8 characters.');
      return;
    }

    if (passwordForm.newPassword !== passwordForm.confirmNewPassword) {
      setPasswordStatus('New password and confirmation do not match.');
      return;
    }

    setIsChangingPassword(true);
    try {
      await changePassword(
        passwordForm.currentPassword,
        passwordForm.newPassword,
        passwordForm.confirmNewPassword
      );
      setPasswordForm({
        currentPassword: '',
        newPassword: '',
        confirmNewPassword: '',
      });
      setPasswordStatus('Password changed successfully');
    } catch (error) {
      setPasswordStatus(error.message || 'Could not change password');
    } finally {
      setIsChangingPassword(false);
    }
  };

  const inputClass = 'w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-700 focus:outline-none focus:border-teal-500 focus:ring-1 focus:ring-teal-500';

  if (isLoading) return <div className="p-8">Loading profile...</div>;

  return (
    <div className="pb-12 max-w-5xl">
      <Header 
        title="Profile & Settings" 
        subtitle="Manage the student profile used for this local FYP demo." 
      />

      <div className="bg-white rounded-2xl p-6 border border-slate-100 shadow-sm flex items-center justify-between mb-8">
        <div className="flex items-center gap-5">
          <div className="w-16 h-16 bg-slate-100 text-slate-400 rounded-2xl flex items-center justify-center">
            <User size={32} />
          </div>
          <div>
            <h2 className="text-xl font-bold text-navy mb-1">{profile.display_name || 'Demo Student'}</h2>
            <p className="text-sm text-slate-500 mb-0.5">{profile.email || 'student@university.edu'}</p>
            <p className="text-xs text-slate-400">Account ID: {user?.id}</p>
          </div>
        </div>
        <button
          form="profile-form"
          type="submit"
          disabled={isSaving}
          className="px-5 py-2.5 border border-teal-500 text-teal-600 rounded-xl text-sm font-medium hover:bg-mint transition-colors flex items-center gap-2 disabled:opacity-60"
        >
          <Save size={16} />
          {isSaving ? 'Saving...' : 'Save Profile'}
        </button>
      </div>

      <form id="profile-form" onSubmit={handleSaveProfile} className="bg-white rounded-2xl p-6 border border-slate-100 shadow-sm mb-8">
        <div className="flex items-center justify-between mb-5">
          <h3 className="font-bold text-navy text-sm flex items-center gap-2">
            <User size={18} className="text-teal-500" />
            Student Profile
          </h3>
          {saveStatus && <span className="text-xs text-teal-600 font-medium">{saveStatus}</span>}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <label className="text-xs font-medium text-slate-500">
            Display Name
            <input className={inputClass} value={profile.display_name || ''} onChange={(e) => handleProfileChange('display_name', e.target.value)} />
          </label>
          <label className="text-xs font-medium text-slate-500">
            Email
            <input className={inputClass} type="email" value={profile.email || ''} onChange={(e) => handleProfileChange('email', e.target.value)} />
          </label>
          <label className="text-xs font-medium text-slate-500">
            Age
            <input className={inputClass} type="number" min="0" value={profile.age ?? ''} onChange={(e) => handleProfileChange('age', e.target.value)} />
          </label>
          <label className="text-xs font-medium text-slate-500">
            Gender
            <input className={inputClass} value={profile.gender || ''} onChange={(e) => handleProfileChange('gender', e.target.value)} />
          </label>
          <label className="text-xs font-medium text-slate-500">
            University
            <input className={inputClass} value={profile.university || ''} onChange={(e) => handleProfileChange('university', e.target.value)} />
          </label>
          <label className="text-xs font-medium text-slate-500">
            Course
            <input className={inputClass} value={profile.course || ''} onChange={(e) => handleProfileChange('course', e.target.value)} />
          </label>
          <label className="text-xs font-medium text-slate-500">
            Year Level
            <input className={inputClass} value={profile.year_level || ''} onChange={(e) => handleProfileChange('year_level', e.target.value)} />
          </label>
          <label className="text-xs font-medium text-slate-500">
            Preferred Language
            <input className={inputClass} value={profile.preferred_language || ''} onChange={(e) => handleProfileChange('preferred_language', e.target.value)} />
          </label>
          <label className="text-xs font-medium text-slate-500 md:col-span-2">
            Emergency Contact
            <input className={inputClass} value={profile.emergency_contact || ''} onChange={(e) => handleProfileChange('emergency_contact', e.target.value)} />
          </label>
        </div>
      </form>

      <form onSubmit={handleChangePassword} className="bg-white rounded-2xl p-6 border border-slate-100 shadow-sm">
        <div className="flex items-center justify-between mb-5">
          <h3 className="font-bold text-navy text-sm flex items-center gap-2">
            <LockKeyhole size={18} className="text-teal-500" />
            Change Password
          </h3>
          {passwordStatus && (
            <span className={`text-xs font-medium ${passwordStatus.includes('success') ? 'text-teal-600' : 'text-danger'}`}>
              {passwordStatus}
            </span>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <label className="text-xs font-medium text-slate-500">
            Current Password
            <input
              className={inputClass}
              type="password"
              value={passwordForm.currentPassword}
              onChange={(e) => handlePasswordChange('currentPassword', e.target.value)}
              required
            />
          </label>
          <label className="text-xs font-medium text-slate-500">
            New Password
            <input
              className={inputClass}
              type="password"
              minLength={8}
              value={passwordForm.newPassword}
              onChange={(e) => handlePasswordChange('newPassword', e.target.value)}
              required
            />
          </label>
          <label className="text-xs font-medium text-slate-500">
            Confirm New Password
            <input
              className={inputClass}
              type="password"
              minLength={8}
              value={passwordForm.confirmNewPassword}
              onChange={(e) => handlePasswordChange('confirmNewPassword', e.target.value)}
              required
            />
          </label>
        </div>

        <div className="mt-5 flex justify-end">
          <button
            type="submit"
            disabled={isChangingPassword}
            className="px-5 py-2.5 border border-teal-500 text-teal-600 rounded-xl text-sm font-medium hover:bg-mint transition-colors flex items-center gap-2 disabled:opacity-60"
          >
            <LockKeyhole size={16} />
            {isChangingPassword ? 'Changing...' : 'Change Password'}
          </button>
        </div>
      </form>
    </div>
  );
}
