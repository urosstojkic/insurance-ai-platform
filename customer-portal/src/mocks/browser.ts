/**
 * MSW Browser Setup
 * Initializes Mock Service Worker for browser environment
 */

import { setupWorker } from 'msw/browser';
import { handlers } from './handlers';

// Create and export the worker
export const worker = setupWorker(...handlers);
