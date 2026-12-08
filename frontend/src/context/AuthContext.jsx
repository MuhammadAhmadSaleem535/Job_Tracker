import { createContext, useContext, useState } from "react";
import * as authApi from "../api/auth";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [isAuthed, setIsAuthed] = useState(!!localStorage.getItem("access"));
  const [role, setRole] = useState(localStorage.getItem("role"));
  const [username, setUsername] = useState(localStorage.getItem("username"));

  const login = async (user, password) => {
    const data = await authApi.login(user, password);
    setIsAuthed(true);
    setRole(data.role);
    setUsername(data.username);
    return data;
  };

  const register = async (user, email, password, userRole) => {
    await authApi.register(user, email, password, userRole);
    return login(user, password);
  };

  const logout = () => {
    authApi.logout();
    setIsAuthed(false);
    setRole(null);
    setUsername(null);
  };

  return (
    <AuthContext.Provider value={{ isAuthed, role, username, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export const useAuth = () => useContext(AuthContext);