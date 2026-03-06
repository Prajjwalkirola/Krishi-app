package com.krishi.app.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.krishi.app.model.Crop;
import com.krishi.app.model.Farmer;

@Repository
public interface CropRepository extends JpaRepository<Crop, Long> {

    List<Crop> findByFarmer(Farmer farmer);

    List<Crop> findByFarmerAndHealthStatus(Farmer farmer, String healthStatus);

    List<Crop> findByFarmerAndType(Farmer farmer, String type);
}
