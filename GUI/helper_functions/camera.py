

from picamera2 import Picamera2
from time import sleep

# returns camera instance
def get_camera():
    camera = Picamera2()
    camera.configure(camera.create_still_configuration())  # Set default still image configuration
    camera.start()
    return camera

# Takes in camera instance and preview time
# displays camera preview for the indicated amount of time
def camera_preview(camera, preveiw_time):
    print("Starting preview")
    camera.start_preview()
    sleep(preveiw_time)
    camera.stop_preview()
    print("Preview stopped")

# Takes in camera instance, output image location, countdown time and preview Boolean
# If preview is true, preview is started
# The code waits the indicated countdown time before the image is taken and stored in the indicated location
# the preview is stopped if it was started
def capture_image(camera,image_out_location, countdown_time = 0, preview = False ):
    if preview:
        camera.start_preview()  # we don't want to use the camera_preview() since it would block this and go and finish that, then stop the preview before the picture is taken
        print("Preview started")

    print(f"Starting countdown to take image {countdown_time} ... ")
    while countdown_time:
        print(countdown_time)
        sleep(1)
        countdown_time -= 1

    camera.capture_file(image_out_location)
    print(f"Image captured and saved at {image_out_location}")

    if preview:
        camera.stop_preview()
        print("Preview stopped")

# Takes in camera instance, output video location, video length, countdown time and preview Boolean
# If preview is true, preview is started
# The code waits the indicated countdown time before the video is taken for the indicated amount of time 
# and stored in the indicated location
# the preview is stopped if it was started
def capture_video(camera,video_out_location, video_length, countdown_time = 0, preview = False):
    if preview:
        camera.start_preview()  # we don't want to use the camera_preview() since it would block this and go and finish that, then stop the preview before the picture is taken
        print("Preview started")
    
    print("Starting countdown to take video")
    while countdown_time:
        print(countdown_time)
        sleep(1)
        countdown_time -= 1
    
    camera.start_recording(video_out_location)
    print(f"Recording for {video_length} seconds")
    sleep(video_length)
    camera.stop_recording()

    print(f"Video saved at {video_out_location}")

    if preview:
        camera.stop_preview()
        print("Preview stopped")
