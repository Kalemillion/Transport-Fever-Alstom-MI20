# usage: reconstruire.sh name start duration
set -e
N=$1; W=/c/Users/Kalem/Downloads/MI20/outils/loc_$N; C=/c/Users/Kalem/Downloads/MI20/outils/colmap/bin/colmap.exe; M=/c/Users/Kalem/Downloads/MI20/outils/openmvs/vc17/x64/Release
rm -rf $W; mkdir -p $W/raw $W/images $W/sparse
cd "/c/Users/Kalem/Downloads/MI20/Intérieur"; ffmpeg -v error -ss $2 -t $3 -i *.mkv -vf fps=10 -q:v 2 $W/raw/f_%04d.jpg
cd $W; python -X utf8 -c "
import cv2,glob,shutil,os
F=sorted(glob.glob('raw/*.jpg'))
for i in range(0,len(F),2):
    g=F[i:i+2]; s=[cv2.Laplacian(cv2.imread(p,0)[::2,::2],cv2.CV_64F).var() for p in g]; shutil.copy(g[s.index(max(s))],'images/'+os.path.basename(g[s.index(max(s))]))
print(len(os.listdir('images')))"
$C feature_extractor --database_path db.db --image_path images --ImageReader.single_camera 1 --ImageReader.camera_model OPENCV --FeatureExtraction.use_gpu 0 --SiftExtraction.max_num_features 12000 > log.txt 2>&1
$C exhaustive_matcher --database_path db.db --FeatureMatching.use_gpu 0 >> log.txt 2>&1
$C mapper --database_path db.db --image_path images --output_path sparse >> log.txt 2>&1
B=$(for d in sparse/*/; do echo "$($C model_analyzer --path $d 2>&1 | grep -oE 'Registered images: [0-9]+' | grep -oE '[0-9]+') $d"; done | sort -rn | head -1 | cut -d' ' -f2)
echo "best $B"; $C model_analyzer --path $B 2>&1 | grep -oE "Registered images: [0-9]+|Points: [0-9]+|reprojection error: [0-9.]+"
$C image_undistorter --image_path images --input_path $B --output_path dense --output_type COLMAP --max_image_size 1600 >> log.txt 2>&1
cd dense; $M/InterfaceCOLMAP.exe -i . -o scene.mvs --image-folder images >> ../log.txt 2>&1
$M/DensifyPointCloud.exe scene.mvs --resolution-level 0 --max-resolution 1600 --number-views 6 >> ../log.txt 2>&1
ls -la scene_dense.ply
