export type User = {
  id: number;
  username: string;
  fullName: string | null;
  role: string;
};

export type LoginRequest = {
  login: string;
  password: string;
};

export type LoginResponse = {
  user: User;
};
