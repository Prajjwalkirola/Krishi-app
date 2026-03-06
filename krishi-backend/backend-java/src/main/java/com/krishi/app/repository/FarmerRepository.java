package com.krishi.app.repository;

import java.util.List;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import com.krishi.app.model.Farmer;

public interface FarmerRepository extends JpaRepository<Farmer, Long> {

    Optional<Farmer> findByPhone(String phone);
    
    List<Farmer> findByDistrict(String district);
    
    List<Farmer> findByState(String state);

    List<Farmer> findByActiveTrue();

    Optional<Farmer> findByIdAndActiveTrue(Long id);
}