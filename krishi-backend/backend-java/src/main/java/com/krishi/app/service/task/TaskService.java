package com.krishi.app.service.task;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import com.krishi.app.model.Crop;
import com.krishi.app.model.Task;
import com.krishi.app.model.User;
import com.krishi.app.repository.TaskRepository;

@Service
public class TaskService {

    @Autowired
    private TaskRepository taskRepository;

    public Task createTask(Task task) {
        return taskRepository.save(task);
    }

    public List<Task> getTasksByUser(User user) {
        return taskRepository.findByUser(user);
    }

    public List<Task> getTasksByUserAndStatus(User user, String status) {
        return taskRepository.findByUserAndStatus(user, status);
    }

    public List<Task> getTasksByUserAndPriority(User user, String priority) {
        return taskRepository.findByUserAndPriority(user, priority);
    }

    public List<Task> getTasksByUserAndDateRange(User user, LocalDate startDate, LocalDate endDate) {
        return taskRepository.findByUserAndDueDateBetween(user, startDate, endDate);
    }

    public List<Task> getTasksByCrop(Crop crop) {
        return taskRepository.findByCrop(crop);
    }

    public Optional<Task> getTaskById(Long id) {
        return taskRepository.findById(id);
    }

    public Task updateTask(Task task) {
        return taskRepository.save(task);
    }

    public void deleteTask(Long id) {
        taskRepository.deleteById(id);
    }
}
