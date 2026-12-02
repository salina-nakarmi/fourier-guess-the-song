from fourier_guess_the_song import main
import spaces


@spaces.GPU
def _gpu_warmup():
    return True

if __name__ == "__main__":
    main()
