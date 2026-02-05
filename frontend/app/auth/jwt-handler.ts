import { authClient } from '@/lib/auth';

/**
 * Handles JWT token operations in the frontend
 */
export class JwtHandler {
  /**
   * Gets the current JWT token from the auth session
   */
  static async getToken(): Promise<string | null> {
    try {
      const token = await authClient.getToken();
      return token;
    } catch (error) {
      console.error('Error getting token:', error);
      return null;
    }
  }

  /**
   * Verifies if the current token is valid
   */
  static async isTokenValid(): Promise<boolean> {
    try {
      const token = await this.getToken();
      if (!token) {
        return false;
      }

      // Decode the token to check if it's expired
      try {
        const payload = JSON.parse(atob(token.split('.')[1]));
        const currentTime = Math.floor(Date.now() / 1000);
        return payload.exp > currentTime;
      } catch (decodeError) {
        console.error('Error decoding token:', decodeError);
        return false;
      }
    } catch (error) {
      console.error('Error validating token:', error);
      return false;
    }
  }

  /**
   * Refreshes the JWT token if needed
   */
  static async refreshToken(): Promise<boolean> {
    // Since we don't have a refresh token mechanism yet,
    // the user would need to re-authenticate
    console.warn('Refresh token not implemented. User needs to re-authenticate.');
    return false;
  }

  /**
   * Clears the current token (logout)
   */
  static async clearToken(): Promise<void> {
    try {
      await authClient.signOut();
    } catch (error) {
      console.error('Error clearing token:', error);
    }
  }
}