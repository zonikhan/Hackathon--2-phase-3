'use client';

import React, { useState, useEffect } from 'react';
import { TodoList } from './TodoList';
import { TodoForm } from './TodoForm';
import useKeyboardNavigation from '../../hooks/useKeyboardNavigation';
import { todoService } from '../../../lib/todoService';

interface Todo {
  id: string;
  text: string;
  completed: boolean;
  createdAt: Date;
}

const TodoDashboardComponent = () => {
  const [todos, setTodos] = useState<Todo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<'all' | 'active' | 'completed'>('all');

  // Load todos from backend on component mount
  useEffect(() => {
    loadTodos();
  }, []);

  const loadTodos = async () => {
    try {
      setLoading(true);
      setError(null);

      const backendTodos = await todoService.getAllTodos();

      // Transform backend todos to match frontend format
      const transformedTodos = backendTodos.map(backendTodo => ({
        id: backendTodo.id,
        text: backendTodo.title,
        completed: backendTodo.status === 'completed',
        createdAt: new Date(backendTodo.created_at)
      }));

      setTodos(transformedTodos);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load todos');
      console.error('Error loading todos:', err);
    } finally {
      setLoading(false);
    }
  };

  // Keyboard navigation for filter controls
  useKeyboardNavigation({
    keys: ['1', '2', '3'],
    handler: (event) => {
      switch (event.key) {
        case '1':
          setFilter('all');
          break;
        case '2':
          setFilter('active');
          break;
        case '3':
          setFilter('completed');
          break;
      }
    }
  });

  const addTodo = async (text: string) => {
    try {
      const newBackendTodo = await todoService.createTodo({ title: text });

      // Transform and add to local state
      const newTodo: Todo = {
        id: newBackendTodo.id,
        text: newBackendTodo.title,
        completed: newBackendTodo.status === 'completed',
        createdAt: new Date(newBackendTodo.created_at)
      };

      setTodos(prev => [...prev, newTodo]);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add todo');
      console.error('Error adding todo:', err);
    }
  };

  const toggleTodo = async (id: string) => {
    try {
      // Find the todo in our local state to get its current status
      const todo = todos.find(t => t.id === id);
      if (!todo) return;

      // Toggle the status and update backend
      const currentStatus = todo.completed ? 'completed' : 'pending';
      const updatedBackendTodo = await todoService.toggleTodoStatus(id, currentStatus as 'pending' | 'in_progress' | 'completed');

      // Update local state
      setTodos(prev =>
        prev.map(t =>
          t.id === id ? { ...t, completed: updatedBackendTodo.status === 'completed' } : t
        )
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update todo');
      console.error('Error toggling todo:', err);
    }
  };

  const deleteTodo = async (id: string) => {
    try {
      await todoService.deleteTodo(id);
      setTodos(prev => prev.filter(todo => todo.id !== id));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete todo');
      console.error('Error deleting todo:', err);
    }
  };

  const filteredTodos = todos.filter(todo => {
    if (filter === 'active') return !todo.completed;
    if (filter === 'completed') return todo.completed;
    return true;
  });

  const filterButtons = [
    { key: 'all', label: 'All', hotkey: '1' },
    { key: 'active', label: 'Active', hotkey: '2' },
    { key: 'completed', label: 'Completed', hotkey: '3' },
  ];

  if (loading) {
    return (
      <div className="w-full max-w-2xl mx-auto">
        <div className="bg-card border border-border rounded-lg shadow-sm p-6">
          <div className="flex justify-center items-center h-32">
            <p className="text-foreground">Loading todos...</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div className="bg-card border border-border rounded-lg shadow-sm p-6">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-6">
          <h2 className="text-2xl font-bold text-foreground">Todo Dashboard</h2>

          <div className="flex flex-wrap gap-2" role="tablist" aria-label="Todo filters">
            {filterButtons.map((btn) => (
              <button
                key={btn.key}
                onClick={() => setFilter(btn.key as any)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    setFilter(btn.key as any);
                  }
                }}
                className={`px-3 py-1 rounded-md text-sm min-w-[70px] transition-colors ${
                  filter === btn.key
                    ? 'bg-primary text-primary-foreground'
                    : 'bg-secondary text-secondary-foreground hover:bg-accent'
                }`}
                role="tab"
                aria-selected={filter === btn.key}
                aria-controls={`panel-${btn.key}`}
                tabIndex={filter === btn.key ? 0 : -1}
              >
                <span className="flex items-center justify-between">
                  {btn.label}
                  <span className="ml-1 text-xs opacity-60">({btn.hotkey})</span>
                </span>
              </button>
            ))}
          </div>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded-md">
            {error}
          </div>
        )}

        <TodoForm onSubmit={addTodo} />

        <div className="mt-8" id={`panel-${filter}`} role="tabpanel" aria-labelledby={`tab-${filter}`}>
          <TodoList
            todos={filteredTodos}
            onToggle={toggleTodo}
            onDelete={deleteTodo}
          />
        </div>
      </div>
    </div>
  );
};

const TodoDashboard = React.memo(TodoDashboardComponent);
TodoDashboard.displayName = 'TodoDashboard';

export default TodoDashboard;
export { TodoDashboard };