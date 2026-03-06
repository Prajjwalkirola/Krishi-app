package com.krishi.app.repository;

import java.time.LocalDate;
import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.krishi.app.model.Crop;
import com.krishi.app.model.Task;
import com.krishi.app.model.User;

@Repository
public interface TaskRepository extends JpaRepository<Task, Long> {

    List<Task> findByUser(User user);

    List<Task> findByUserAndStatus(User user, String status);

    List<Task> findByUserAndPriority(User user, String priority);

    List<Task> findByUserAndDueDateBetween(User user, LocalDate startDate, LocalDate endDate);

    List<Task> findByCrop(Crop crop);

    List<Task> findByUserAndCrop(User user, Crop crop);

    long countByStatusIgnoreCase(String status);
}
