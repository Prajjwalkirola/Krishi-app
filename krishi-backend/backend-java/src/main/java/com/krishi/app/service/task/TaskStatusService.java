package com.krishi.app.service.task;

import java.time.LocalDateTime;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.krishi.app.exception.ResourceNotFoundException;
import com.krishi.app.model.CropTask;
import com.krishi.app.repository.CropTaskRepository;

@Service
@Transactional
public class TaskStatusService {

    private final CropTaskRepository cropTaskRepository;

    public TaskStatusService(CropTaskRepository cropTaskRepository) {
        this.cropTaskRepository = cropTaskRepository;
    }

    /**
     * ✅ Mark task as completed
     */
    public void markCompleted(Long taskId) {

        CropTask task = cropTaskRepository
                .findByIdAndActiveTrue(taskId)
                .orElseThrow(() -> new ResourceNotFoundException("Task not found or inactive"));

        if (!task.isCompleted()) {
            task.setCompleted(true);
            task.setCompletedAt(LocalDateTime.now());
            cropTaskRepository.save(task);
        }
    }

    /**
     * 🔄 Reopen a completed task (optional use case)
     */
    public void reopenTask(Long taskId) {

        CropTask task = cropTaskRepository
                .findByIdAndActiveTrue(taskId)
                .orElseThrow(() -> new ResourceNotFoundException("Task not found or inactive"));

        task.setCompleted(false);
        task.setCompletedAt(null);
        cropTaskRepository.save(task);
    }

    /**
     * ❌ Soft delete task
     */
    public void deactivateTask(Long taskId) {

        CropTask task = cropTaskRepository
                .findByIdAndActiveTrue(taskId)
                .orElseThrow(() -> new ResourceNotFoundException("Task not found or inactive"));

        task.setActive(false);
        cropTaskRepository.save(task);
    }
}