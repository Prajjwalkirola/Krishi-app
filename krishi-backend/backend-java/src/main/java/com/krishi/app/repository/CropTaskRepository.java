package com.krishi.app.repository;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import com.krishi.app.model.CropTask;

public interface CropTaskRepository extends JpaRepository<CropTask, Long> {

    Optional<CropTask> findByIdAndActiveTrue(Long id);

    List<CropTask> findByCropIdAndActiveTrue(Long cropId);

    List<CropTask> findByCropIdAndActiveTrueOrderByDueDateAsc(Long cropId);

    boolean existsByCropIdAndActiveTrue(Long cropId);

    List<CropTask> findByActiveTrueAndCompletedFalseAndDueDateLessThanEqual(LocalDate date);
}
