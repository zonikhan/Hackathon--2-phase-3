// Todo API client for the frontend that connects to backend API
// Connects to the backend Todo service running on http://localhost:8000

interface Todo {
  id: string;
  title: string;
  description?: string;
  status: 'pending' | 'in_progress' | 'completed';
  priority?: 'low' | 'medium' | 'high';
  due_date?: string;
  category?: string;
  user_id: string;
  created_at: string;
  updated_at: string;
}

interface CreateTodoData {
  title: string;
  description?: string;
  status?: 'pending' | 'in_progress' | 'completed';
  priority?: 'low' | 'medium' | 'high';
  due_date?: string;
  category?: string;
}

interface UpdateTodoData {
  title?: string;
  description?: string;
  status?: 'pending' | 'in_progress' | 'completed';
  priority?: 'low' | 'medium' | 'high';
  due_date?: string;
  category?: string;
}

class TodoService {
  private readonly apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';

  async getAllTodos(): Promise<Todo[]> {
    try {
      const token = localStorage.getItem('token');

      const response = await fetch(`${this.apiUrl}/api/v1/todos/`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
      });

      if (!response.ok) {
        let errorData;
        try {
          errorData = await response.json();
        } catch (e) {
          // If response is not JSON, create a generic error
          errorData = { detail: `HTTP Error: ${response.status} ${response.statusText}` };
        }

        if (response.status === 401) {
          throw new Error('Unauthorized. Please log in again.');
        }
        throw new Error(errorData.detail || errorData.message || `Failed to fetch todos: ${response.status} ${response.statusText}`);
      }

      const todos = await response.json();
      return todos;
    } catch (error) {
      console.error('Error fetching todos:', error);
      throw error;
    }
  }

  async createTodo(todoData: CreateTodoData): Promise<Todo> {
    try {
      const token = localStorage.getItem('token');

      const response = await fetch(`${this.apiUrl}/api/v1/todos/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify(todoData),
      });

      if (!response.ok) {
        let errorData;
        try {
          errorData = await response.json();
        } catch (e) {
          // If response is not JSON, create a generic error
          errorData = { detail: `HTTP Error: ${response.status} ${response.statusText}` };
        }

        if (response.status === 401) {
          throw new Error('Unauthorized. Please log in again.');
        }
        throw new Error(errorData.detail || errorData.message || `Failed to create todo: ${response.status} ${response.statusText}`);
      }

      const todo = await response.json();
      return todo;
    } catch (error) {
      console.error('Error creating todo:', error);
      throw error;
    }
  }

  async updateTodo(id: string, todoData: UpdateTodoData): Promise<Todo> {
    try {
      const token = localStorage.getItem('token');

      const response = await fetch(`${this.apiUrl}/api/v1/todos/${id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify(todoData),
      });

      if (!response.ok) {
        let errorData;
        try {
          errorData = await response.json();
        } catch (e) {
          // If response is not JSON, create a generic error
          errorData = { detail: `HTTP Error: ${response.status} ${response.statusText}` };
        }

        if (response.status === 401) {
          throw new Error('Unauthorized. Please log in again.');
        }
        throw new Error(errorData.detail || errorData.message || `Failed to update todo: ${response.status} ${response.statusText}`);
      }

      const todo = await response.json();
      return todo;
    } catch (error) {
      console.error('Error updating todo:', error);
      throw error;
    }
  }

  async deleteTodo(id: string): Promise<void> {
    try {
      const token = localStorage.getItem('token');

      const response = await fetch(`${this.apiUrl}/api/v1/todos/${id}`, {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
      });

      if (!response.ok) {
        let errorData;
        try {
          errorData = await response.json();
        } catch (e) {
          // If response is not JSON, create a generic error
          errorData = { detail: `HTTP Error: ${response.status} ${response.statusText}` };
        }

        if (response.status === 401) {
          throw new Error('Unauthorized. Please log in again.');
        }
        throw new Error(errorData.detail || errorData.message || `Failed to delete todo: ${response.status} ${response.statusText}`);
      }

      // Response will be either success message or nothing depending on backend implementation
    } catch (error) {
      console.error('Error deleting todo:', error);
      throw error;
    }
  }

  async toggleTodoStatus(id: string, currentStatus: 'pending' | 'in_progress' | 'completed'): Promise<Todo> {
    // Determine the next status based on current status
    let newStatus: 'pending' | 'in_progress' | 'completed';
    if (currentStatus === 'completed') {
      newStatus = 'pending';
    } else {
      newStatus = 'completed';
    }

    return this.updateTodo(id, { status: newStatus });
  }
}

// Export a singleton instance of the TodoService
export const todoService = new TodoService();

// Export types for convenience
export type { Todo, CreateTodoData, UpdateTodoData };