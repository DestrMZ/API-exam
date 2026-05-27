import { Navigate, Outlet, useLocation } from "react-router-dom";

import { useAuth } from "../../features/auth/model/AuthProvider";
import { Loader } from "../../shared/ui/Loader";

export function RequireAuth() {
  const location = useLocation();
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return <Loader />;
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <Outlet />;
}
