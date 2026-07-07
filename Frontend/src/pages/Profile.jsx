import { useState } from "react";
import { useAuth } from "../context/AuthContext";
import { authApi } from "../services";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../api/client";

export default function Profile() {
  const { user, updateUser } = useAuth();
  const toast = useToast();

  const [profile, setProfile] = useState({
    full_name: user?.full_name || "",
    email: user?.email || "",
  });
  const [pwd, setPwd] = useState({ current_password: "", new_password: "" });
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPwd, setSavingPwd] = useState(false);

  const saveProfile = async (e) => {
    e.preventDefault();
    setSavingProfile(true);
    try {
      const updated = await authApi.updateProfile(profile);
      updateUser(updated);
      toast.success("Profile updated");
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setSavingProfile(false);
    }
  };

  const changePassword = async (e) => {
    e.preventDefault();
    if (pwd.new_password.length < 8) {
      toast.error("New password must be at least 8 characters");
      return;
    }
    setSavingPwd(true);
    try {
      await authApi.changePassword(pwd);
      toast.success("Password changed");
      setPwd({ current_password: "", new_password: "" });
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setSavingPwd(false);
    }
  };

  return (
    <div className="profile-page">
      <h1>My profile</h1>
      <div className="profile-grid">
        <form className="card" onSubmit={saveProfile}>
          <h3>Account details</h3>
          <label>
            Username
            <input value={user?.username || ""} disabled />
          </label>
          <label>
            Full name
            <input
              value={profile.full_name}
              onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
            />
          </label>
          <label>
            Email
            <input
              type="email"
              value={profile.email}
              onChange={(e) => setProfile({ ...profile, email: e.target.value })}
            />
          </label>
          <button className="btn btn-primary" type="submit" disabled={savingProfile}>
            {savingProfile ? "Saving..." : "Save changes"}
          </button>
        </form>

        <form className="card" onSubmit={changePassword}>
          <h3>Change password</h3>
          <label>
            Current password
            <input
              type="password"
              value={pwd.current_password}
              onChange={(e) => setPwd({ ...pwd, current_password: e.target.value })}
              required
            />
          </label>
          <label>
            New password
            <input
              type="password"
              value={pwd.new_password}
              onChange={(e) => setPwd({ ...pwd, new_password: e.target.value })}
              required
              minLength={8}
            />
          </label>
          <button className="btn btn-primary" type="submit" disabled={savingPwd}>
            {savingPwd ? "Updating..." : "Update password"}
          </button>
        </form>
      </div>
    </div>
  );
}
