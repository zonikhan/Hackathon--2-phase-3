// Authentication client for the frontend that connects to backend API
// Connects to the backend authentication service running on http://localhost:8000

interface SignInCredentials {
  email: string;
  password: string;
}

interface SignUpCredentials {
  email: string;
  password: string;
  username?: string;
  name?: string;
}

interface User {
  id: string;
  email: string;
  name: string;
}

interface AuthResponse {
  success: boolean;
  message: string;
  access_token?: string;
  token_type?: string;
  user_id?: string;
  username?: string;
}

class AuthClient {
  private currentUser: User | null = null;
  private isAuthenticated: boolean = false;
  private readonly apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';

  constructor() {
    // Check if user is already logged in from localStorage
    const storedUser = typeof window !== 'undefined' ? localStorage.getItem('user') : null;
    const storedToken = typeof window !== 'undefined' ? localStorage.getItem('token') : null;

    if (storedUser && storedToken) {
      this.currentUser = JSON.parse(storedUser);
      this.isAuthenticated = true;
    }
  }

  async signIn(credentials: SignInCredentials): Promise<{ user: User; token: string }> {
    try {
      // For login_simple, we need to send form data, not JSON
      const formData = new FormData();
      formData.append('username', credentials.email);
      formData.append('password', credentials.password);

      const response = await fetch(`${this.apiUrl}/login_simple`, {
        method: 'POST',
        body: formData,
      });

      // Only try to parse JSON if the response has content
      let data: any;
      try {
        data = await response.json();
      } catch (e) {
        // If JSON parsing fails, create a generic error response
        throw new Error(`HTTP Error: ${response.status} ${response.statusText}`);
      }

      // Check if response indicates success (check both HTTP status and success field)
      const isSuccess = response.ok && (data.success === true);

      if (!isSuccess) {
        // Handle error response properly
        const errorMessage = data.message || data.detail || `Login failed: ${response.status} ${response.statusText}`;
        throw new Error(errorMessage);
      }

      if (!data.access_token) {
        throw new Error('No access token received from server');
      }

      // Create user object from response - handle both simple and standard response formats
      const user: User = {
        id: data.user_id || data.id || 'unknown',
        email: data.email || credentials.email,
        name: data.username || data.name || data.first_name || credentials.name || credentials.email.split('@')[0],
      };

      // Store user and token in localStorage
      if (typeof window !== 'undefined') {
        localStorage.setItem('user', JSON.stringify(user));
        localStorage.setItem('token', data.access_token);
      }

      this.currentUser = user;
      this.isAuthenticated = true;

      return {
        user: user,
        token: data.access_token
      };
    } catch (error) {
      console.error('Login error:', error);
      // Re-throw the original error to preserve the message
      throw error;
    }
  }

  async signUp(credentials: SignUpCredentials): Promise<{ user: User; token: string }> {
    try {
      // For register_simple, we need to send form data, not JSON
      const formData = new FormData();
      formData.append('username', credentials.username || credentials.email);
      formData.append('password', credentials.password);
      formData.append('email', credentials.email || `${credentials.username || 'user'}@example.com`);

      const response = await fetch(`${this.apiUrl}/register_simple`, {
        method: 'POST',
        body: formData,
      });

      // Only try to parse JSON if the response has content
      let data: any;
      try {
        data = await response.json();
      } catch (e) {
        // If JSON parsing fails, create a generic error response
        throw new Error(`HTTP Error: ${response.status} ${response.statusText}`);
      }

      // Check if response indicates success (check both HTTP status and success field)
      const isSuccess = response.ok && (data.success === true);

      if (!isSuccess) {
        // Handle error response properly
        const errorMessage = data.message || data.detail || `Registration failed: ${response.status} ${response.statusText}`;
        throw new Error(errorMessage);
      }

      if (!data.access_token) {
        throw new Error('No access token received from server');
      }

      // Create user object from response - handle both simple and standard response formats
      const user: User = {
        id: data.user_id || data.id || 'unknown',
        email: data.email || credentials.email,
        name: data.username || data.name || data.first_name || credentials.name || credentials.email?.split('@')[0] || credentials.username || 'User',
      };

      // Store user and token in localStorage
      if (typeof window !== 'undefined') {
        localStorage.setItem('user', JSON.stringify(user));
        localStorage.setItem('token', data.access_token);
      }

      this.currentUser = user;
      this.isAuthenticated = true;

      return {
        user: user,
        token: data.access_token
      };
    } catch (error) {
      console.error('Registration error:', error);
      // Re-throw the original error to preserve the message
      throw error;
    }
  }

  async signOut(): Promise<void> {
    // Clear user data from localStorage
    if (typeof window !== 'undefined') {
      localStorage.removeItem('user');
      localStorage.removeItem('token');
    }

    this.currentUser = null;
    this.isAuthenticated = false;
  }

  async getCurrentUser(): Promise<User | null> {
    if (this.currentUser) {
      return this.currentUser;
    }

    // Check if user data exists in localStorage
    const storedUser = typeof window !== 'undefined' ? localStorage.getItem('user') : null;
    if (storedUser) {
      this.currentUser = JSON.parse(storedUser);
      this.isAuthenticated = true;
      return this.currentUser;
    }

    return null;
  }

  async isAuthenticatedUser(): Promise<boolean> {
    return this.isAuthenticated;
  }

  async getToken(): Promise<string | null> {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('token');
    }
    return null;
  }

  async getSession(): Promise<{ user: User; token: string } | null> {
    const token = await this.getToken();
    const user = await this.getCurrentUser();

    if (token && user) {
      return {
        user,
        token
      };
    }

    return null;
  }

  async getAuthHeaders(): Promise<Record<string, string>> {
    const token = await this.getToken();

    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    return headers;
  }
}

// Export a singleton instance of the AuthClient
export const authClient = new AuthClient();

// Export types for convenience
export type { User, SignInCredentials, SignUpCredentials };