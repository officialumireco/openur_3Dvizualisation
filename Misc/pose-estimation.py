import cv2
import numpy as np
import glob

def estimate_camera_trajectory(image_folder, K):
    """
    Estimates the camera pose trajectory from a sorted sequence of images.
    
    Parameters:
    image_folder (str): Path to directory containing images (e.g., 'sequence/*.png')
    K (np.ndarray): 3x3 Camera Intrinsic Matrix
    """
    # Load and sort image paths to ensure chronological tracking
    image_paths = sorted(glob.glob(image_folder))
    if len(image_paths) < 2:
        print("Error: Need at least two images to estimate pose trajectory.")
        return

    # Initialize SIFT detector for high-quality feature extraction
    sift = cv2.SIFT_create()
    
    # Initialize FLANN matcher for fast feature matching
    FLANN_INDEX_KDTREE = 1
    index_params = dict(algorithm=FLANN_INDEX_KDTREE, trees=5)
    search_params = dict(checks=50)
    matcher = cv2.FlannBasedMatcher(index_params, search_params)

    # Initialize global camera pose (First frame is the origin)
    R_w = np.eye(3, dtype=np.float64)
    t_w = np.zeros((3, 1), dtype=np.float64)

    print(f"Frame 000: Translation: {t_w.ravel()}")

    # Read the first frame
    prev_img = cv2.imread(image_paths[0], cv2.IMREAD_GRAYSCALE)
    prev_kp, prev_des = sift.detectAndCompute(prev_img, None)

    # Loop through the remaining image sequence
    for i in range(1, len(image_paths)):
        curr_img = cv2.imread(image_paths[i], cv2.IMREAD_GRAYSCALE)
        curr_kp, curr_des = sift.detectAndCompute(curr_img, None)

        if prev_des is None or curr_des is None:
            continue

        # Match features between previous and current frame using k-NN
        matches = matcher.knnMatch(prev_des, curr_des, k=2)

        # Apply Lowe's ratio test to filter out ambiguous matches
        good_matches = []
        for m, n in matches:
            if m.distance < 0.7 * n.distance:
                good_matches.append(m)

        if len(good_matches) < 8:
            print(f"Warning: Not enough matches in frame {i} ({len(good_matches)} found). Skipping.")
            continue

        # Extract 2D pixel coordinates of matching features
        pts_prev = np.float32([prev_kp[m.queryIdx].pt for m in good_matches])
        pts_curr = np.float32([curr_kp[m.trainIdx].pt for m in good_matches])

        # Compute the Essential Matrix using RANSAC to eliminate outliers
        E, mask = cv2.findEssentialMat(
            pts_prev, 
            pts_curr, 
            cameraMatrix=K, 
            method=cv2.RANSAC, 
            prob=0.999, 
            threshold=1.0
        )

        # Recover the relative rotation (R) and translation (t) from the Essential Matrix
        _, R, t, _ = cv2.recoverPose(E, pts_prev, pts_curr, cameraMatrix=K, mask=mask)

        # Update global pose trajectory (Relative composition)
        # Note: 't' from recoverPose is unit-scaled; absolute scale needs odometry or depth
        t_w = t_w + R_w @ t
        R_w = R_w @ R

        print(f"Frame {i:03d}: Translation: {t_w.ravel()}")

        # Prepare for next frame iteration
        prev_kp, prev_des = curr_kp, curr_des

# Example Usage
if __name__ == "__main__":
    # Define your calibrated camera intrinsic matrix (focal lengths and principal point)
    # Replace these placeholder values with your actual camera calibration parameters
    camera_matrix = np.array([
        [800.0,   0.0, 640.0],
        [  0.0, 800.0, 360.0],
        [  0.0,   0.0,   1.0]
    ], dtype=np.float64)

    # Path pattern matching your image sequence files
    sequence_path = "/Volumes/Storage/test-images/*.jpg" 
    
    estimate_camera_trajectory(sequence_path, camera_matrix)
